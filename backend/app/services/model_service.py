
from pathlib import Path
from io import BytesIO

import torch
import torch.nn as nn

from PIL import Image, ImageOps, UnidentifiedImageError

from torchvision import models, transforms


# --------------------------------------------------
# MODEL CONFIGURATION
# --------------------------------------------------

# Project root:
# OralAI-AI-Powered-Oral-Cancer-Screening-Platform/

PROJECT_ROOT = Path(__file__).resolve().parents[3]

MODEL_PATH = PROJECT_ROOT / "model" / "oral_cancer_model.pth"


# These labels MUST match the original ImageFolder class_to_idx.
# Verify this mapping in your training notebook.

CLASS_NAMES = ["CANCER", "NON CANCER"]

IMAGE_SIZE = 300

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# --------------------------------------------------
# IMAGE PREPROCESSING
# --------------------------------------------------

# During inference, we do NOT apply RandomHorizontalFlip
# or RandomRotation because those are training augmentations.

inference_transform = transforms.Compose([

    transforms.Resize((IMAGE_SIZE, IMAGE_SIZE)),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )

])


# --------------------------------------------------
# MODEL SERVICE
# --------------------------------------------------

class OralCancerModel:

    def __init__(self):

        self.device = DEVICE

        self.model = self._load_model()


    def _load_model(self):

        """
        Reconstruct EfficientNet-B3 and load trained weights.
        """

        if not MODEL_PATH.exists():

            raise FileNotFoundError(
                f"Model file not found: {MODEL_PATH}"
            )


        # Recreate the same EfficientNet-B3 architecture.
        # weights=None prevents downloading pretrained weights.
        # The saved state dictionary will supply the trained weights.

        model = models.efficientnet_b3(weights=None)


        # Replace the final classifier with two output classes.

        num_features = model.classifier[1].in_features

        model.classifier[1] = nn.Linear(
            num_features,
            len(CLASS_NAMES)
        )


        # Load the saved state dictionary.

        try:

            checkpoint = torch.load(
                MODEL_PATH,
                map_location=self.device,
                weights_only=True
            )

        except TypeError:

            # Compatibility fallback for older PyTorch versions.
            # Only load a trusted model file.

            checkpoint = torch.load(
                MODEL_PATH,
                map_location=self.device
            )


        # Support a plain state_dict or common checkpoint wrappers.

        if isinstance(checkpoint, dict):

            if "state_dict" in checkpoint:
                state_dict = checkpoint["state_dict"]

            elif "model_state_dict" in checkpoint:
                state_dict = checkpoint["model_state_dict"]

            else:
                state_dict = checkpoint

        else:

            raise ValueError(
                "Unexpected model checkpoint format."
            )


        # Handle weights saved using DataParallel.

        if any(key.startswith("module.") for key in state_dict):

            state_dict = {
                key.replace("module.", "", 1): value
                for key, value in state_dict.items()
            }


        # Load the trained weights into the architecture.

        model.load_state_dict(state_dict, strict=True)


        # Move the model to CPU or GPU.

        model.to(self.device)


        # Set inference mode.

        model.eval()


        print(f"OralAI model loaded successfully on {self.device}")

        return model


    def predict(self, image_bytes):

        """
        Process an uploaded image and return the model prediction.
        """

        try:

            # First open and verify that the uploaded content
            # is a valid image.

            with Image.open(BytesIO(image_bytes)) as image:

                image.verify()


            # Reopen the image after verification.

            with Image.open(BytesIO(image_bytes)) as image:

                image = ImageOps.exif_transpose(image)

                image = image.convert("RGB")


                # Apply the same inference preprocessing.

                input_tensor = inference_transform(image)


                # Add batch dimension.
                # Shape becomes: [1, 3, 300, 300]

                input_tensor = input_tensor.unsqueeze(0)


                # Move input to the same device as the model.

                input_tensor = input_tensor.to(self.device)


            # Disable gradient calculations.
            # We only need predictions, not training.

            with torch.inference_mode():

                outputs = self.model(input_tensor)


                # Convert raw model scores into probabilities.

                probabilities = torch.softmax(outputs, dim=1)


                # Get the class with the highest probability.

                confidence, predicted_index = torch.max(
                    probabilities,
                    dim=1
                )


                predicted_index = predicted_index.item()

                confidence = confidence.item()


                # Return probabilities for both classes.

                class_probabilities = {
                    CLASS_NAMES[index]: round(
                        probabilities[0][index].item() * 100,
                        2
                    )
                    for index in range(len(CLASS_NAMES))
                }


                return {

                    "predicted_class": CLASS_NAMES[predicted_index],

                    "confidence": round(confidence * 100, 2),

                    "probabilities": class_probabilities

                }


        except (
            UnidentifiedImageError,
            OSError,
            Image.DecompressionBombError
        ) as error:

            raise ValueError(
                "The uploaded file is not a valid or supported image."
            ) from error


# --------------------------------------------------
# LOAD MODEL ONLY ONCE
# --------------------------------------------------

_model_instance = None


def get_model():

    """
    Reuse the same model instance for future requests.

    This avoids loading the model weights every time
    a user uploads an image.
    """

    global _model_instance

    if _model_instance is None:

        _model_instance = OralCancerModel()


    return _model_instance
