
from flask import (
    Blueprint,
    render_template,
    request,
    jsonify
)

from app.services.model_service import get_model


screening_bp = Blueprint(
    "screening",
    __name__
)


# Maximum upload size: 8 MB
MAX_IMAGE_SIZE = 8 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    "jpg",
    "jpeg",
    "png",
    "webp"
}


def allowed_file(filename):

    """
    Check whether the uploaded filename has an allowed extension.
    """

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# --------------------------------------------------
# SCREENING PAGE
# --------------------------------------------------

@screening_bp.route("/screening")
def screening_page():

    return render_template("screening.html")


# --------------------------------------------------
# IMAGE PREDICTION API
# --------------------------------------------------

@screening_bp.route(
    "/api/screening/predict",
    methods=["POST"]
)
def predict_image():

    """
    Receive an uploaded image and return model prediction.
    """

    # Check whether the request contains an image.

    if "image" not in request.files:

        return jsonify({

            "status": "error",

            "message": "No image was uploaded."

        }), 400


    uploaded_file = request.files["image"]


    if uploaded_file.filename == "":

        return jsonify({

            "status": "error",

            "message": "Please select an image."

        }), 400


    # Validate file extension.

    if not allowed_file(uploaded_file.filename):

        return jsonify({

            "status": "error",

            "message": "Only JPG, JPEG, PNG and WEBP images are allowed."

        }), 400


    # Read the uploaded file into memory.

    image_bytes = uploaded_file.read()


    if not image_bytes:

        return jsonify({

            "status": "error",

            "message": "The uploaded image is empty."

        }), 400


    # Validate file size.

    if len(image_bytes) > MAX_IMAGE_SIZE:

        return jsonify({

            "status": "error",

            "message": "Image size must not exceed 8 MB."

        }), 413


    try:

        # Get the already-loaded model.

        model = get_model()


        # Run prediction.

        prediction = model.predict(image_bytes)


        return jsonify({

            "status": "success",

            "message": "Image analysis completed.",

            "result": prediction,

            "disclaimer": (
                "This is an experimental AI model output, "
                "not a medical diagnosis. Consult a qualified "
                "healthcare professional."
            )

        }), 200


    except ValueError as error:

        return jsonify({

            "status": "error",

            "message": str(error)

        }), 400


    except FileNotFoundError:

        return jsonify({

            "status": "error",

            "message": (
                "The trained model file was not found. "
                "Check the model folder and filename."
            )

        }), 500


    except Exception as error:

        # Log the technical error on the server.
        # Do not expose internal details to the user.

        print("Prediction error:", repr(error))


        return jsonify({

            "status": "error",

            "message": (
                "An unexpected error occurred while "
                "processing the image."
            )

        }), 500
