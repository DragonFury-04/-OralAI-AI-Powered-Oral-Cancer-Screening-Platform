from flask import Blueprint, jsonify


api_bp = Blueprint(
    "api",
    __name__,
    url_prefix="/api"
)


@api_bp.route("/health", methods=["GET"])
def health_check():

    return jsonify({
        "status": "success",
        "message": "OralAI backend is running",
        "application": "OralAI"
    }), 200