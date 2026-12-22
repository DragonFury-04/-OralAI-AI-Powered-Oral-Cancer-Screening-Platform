
// =====================================
// ORALAI IMAGE SCREENING
// =====================================

const imageInput = document.getElementById("imageInput");
const uploadArea = document.getElementById("uploadArea");

const previewContainer = document.getElementById("previewContainer");
const imagePreview = document.getElementById("imagePreview");
const fileName = document.getElementById("fileName");

const predictButton = document.getElementById("predictButton");
const removeImageButton = document.getElementById("removeImage");

const errorMessage = document.getElementById("errorMessage");
const loadingContainer = document.getElementById("loadingContainer");
const resultContainer = document.getElementById("resultContainer");

const newAnalysisButton = document.getElementById("newAnalysisButton");


// =====================================
// CONFIGURATION
// =====================================

const MAX_FILE_SIZE = 8 * 1024 * 1024;

const ALLOWED_TYPES = [
    "image/jpeg",
    "image/png",
    "image/webp"
];

let selectedFile = null;
let previewUrl = null;


// =====================================
// ERROR MESSAGE
// =====================================

function showError(message) {

    errorMessage.textContent = message;

    errorMessage.hidden = false;

}


function clearError() {

    errorMessage.textContent = "";

    errorMessage.hidden = true;

}


// =====================================
// RESET PREVIEW
// =====================================

function resetUpload() {

    selectedFile = null;

    imageInput.value = "";

    if (previewUrl) {

        URL.revokeObjectURL(previewUrl);

        previewUrl = null;

    }

    imagePreview.src = "";

    fileName.textContent = "";

    previewContainer.hidden = true;

    predictButton.disabled = true;

    resultContainer.hidden = true;

    clearError();

}


// =====================================
// VALIDATE IMAGE
// =====================================

function validateImage(file) {

    if (!file) {

        return "Please select an image.";

    }

    if (!ALLOWED_TYPES.includes(file.type)) {

        return "Please upload a JPG, JPEG, PNG or WEBP image.";

    }

    if (file.size > MAX_FILE_SIZE) {

        return "Image size must not exceed 8 MB.";

    }

    if (file.size === 0) {

        return "The selected file is empty.";

    }

    return null;

}


// =====================================
// HANDLE IMAGE SELECTION
// =====================================

function handleImageSelection(file) {

    clearError();

    resultContainer.hidden = true;

    const validationError = validateImage(file);

    if (validationError) {

        resetUpload();

        showError(validationError);

        return;

    }

    selectedFile = file;

    // Release the previous preview URL.

    if (previewUrl) {

        URL.revokeObjectURL(previewUrl);

    }

    // Create a temporary browser URL for preview.

    previewUrl = URL.createObjectURL(file);

    imagePreview.src = previewUrl;

    fileName.textContent = file.name;

    previewContainer.hidden = false;

    predictButton.disabled = false;

}


// =====================================
// FILE INPUT
// =====================================

imageInput.addEventListener("change", function () {

    const file = imageInput.files[0];

    handleImageSelection(file);

});


// =====================================
// REMOVE IMAGE
// =====================================

removeImageButton.addEventListener("click", function () {

    resetUpload();

});


// =====================================
// DRAG AND DROP
// =====================================

uploadArea.addEventListener("dragover", function (event) {

    event.preventDefault();

    uploadArea.classList.add("drag-over");

});


uploadArea.addEventListener("dragleave", function () {

    uploadArea.classList.remove("drag-over");

});


uploadArea.addEventListener("drop", function (event) {

    event.preventDefault();

    uploadArea.classList.remove("drag-over");

    const file = event.dataTransfer.files[0];

    if (!file) return;

    handleImageSelection(file);

});


// =====================================
// DISPLAY PREDICTION
// =====================================

function displayResult(result, disclaimer) {

    const predictionLabel =
        document.getElementById("predictionLabel");

    const confidenceValue =
        document.getElementById("confidenceValue");

    const confidenceFill =
        document.getElementById("confidenceFill");

    const cancerProbability =
        document.getElementById("cancerProbability");

    const nonCancerProbability =
        document.getElementById("nonCancerProbability");

    const resultDisclaimer =
        document.getElementById("resultDisclaimer");


    // Display predicted class.

    predictionLabel.textContent = result.predicted_class;


    // Display confidence.

    confidenceValue.textContent =
        `${result.confidence}%`;


    confidenceFill.style.width =
        `${Math.max(0, Math.min(100, result.confidence))}%`;


    // Display both class probabilities.

    cancerProbability.textContent =
        `${result.probabilities["CANCER"]}%`;


    nonCancerProbability.textContent =
        `${result.probabilities["NON CANCER"]}%`;


    // Display disclaimer.

    resultDisclaimer.textContent = disclaimer;


    resultContainer.hidden = false;

    resultContainer.scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

}


// =====================================
// SEND IMAGE TO FLASK
// =====================================

predictButton.addEventListener("click", async function () {

    if (!selectedFile) {

        showError("Please select an image first.");

        return;

    }


    clearError();

    resultContainer.hidden = true;

    loadingContainer.hidden = false;

    predictButton.disabled = true;


    try {

        // FormData is used to send files through HTTP.

        const formData = new FormData();

        formData.append("image", selectedFile);


        // Send the image to Flask.

        const response = await fetch(
            "/api/screening/predict",
            {
                method: "POST",
                body: formData
            }
        );


        const data = await response.json();


        if (!response.ok) {

            throw new Error(
                data.message || "Image processing failed."
            );

        }


        // Display the model output.

        if (data.status === "success") {

            displayResult(
                data.result,
                data.disclaimer
            );

        } else {

            throw new Error(
                data.message || "Prediction failed."
            );

        }


    } catch (error) {

        showError(error.message);


    } finally {

        loadingContainer.hidden = true;

        predictButton.disabled = !selectedFile;

    }

});


// =====================================
// ANALYZE ANOTHER IMAGE
// =====================================

newAnalysisButton.addEventListener("click", function () {

    resetUpload();

    document.querySelector(".upload-card").scrollIntoView({
        behavior: "smooth",
        block: "start"
    });

});
