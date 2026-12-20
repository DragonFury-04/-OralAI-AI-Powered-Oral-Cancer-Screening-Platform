
from flask import Blueprint, render_template

# Create a Blueprint for the main website routes
main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def home():
    return render_template("home.html")
