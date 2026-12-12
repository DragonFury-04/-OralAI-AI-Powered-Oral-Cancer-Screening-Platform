from pathlib import Path

from flask import Flask

from app.config import Config


# Find the OralAI project root
BASE_DIR = Path(__file__).resolve().parents[2]


def create_app():

    app = Flask(
        __name__,
        template_folder=str(
            BASE_DIR / "frontend" / "templates"
        ),
        static_folder=str(
            BASE_DIR / "frontend" / "static"
        ),
        static_url_path="/static"
    )

    # Load application configuration
    app.config.from_object(Config)

    # Import Blueprints
    from app.routes.main import main_bp
    from app.routes.api import api_bp

    # Register Blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(api_bp)

    return app