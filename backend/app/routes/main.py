
from flask import Blueprint, render_template, jsonify

# Create a Blueprint for the main website routes
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    """
    Render the OralAI homepage.
    """
    return render_template("home.html")


@main_bp.route("/api/health")
def health_check():
    """
    Check whether the backend is running.
    """
    return jsonify({
        "status": "success",
        "message": "OralAI backend is running"
    })
