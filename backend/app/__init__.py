
from flask import Flask


def create_app():
    """
    Application factory.

    Creates and configures the Flask application.
    """

    app = Flask(
        __name__,
        template_folder="../../frontend/templates",
        static_folder="../../frontend/static",
        static_url_path="/static"
    )

    # Register application routes
    from app.routes.main import main_bp

    app.register_blueprint(main_bp)

    return app
