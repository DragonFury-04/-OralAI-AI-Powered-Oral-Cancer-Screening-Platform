
from flask import Flask, jsonify


def create_app():

    app = Flask(
        __name__,
        template_folder="../../frontend/templates",
        static_folder="../../frontend/static",
        static_url_path="/static"
    )


    # Application configuration

    app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024


    # Register main routes

    from app.routes.main import main_bp

    app.register_blueprint(main_bp)


    # Register screening routes

    from app.routes.screening import screening_bp

    app.register_blueprint(screening_bp)


    # Return JSON for oversized upload requests

    @app.errorhandler(413)
    def request_entity_too_large(error):

        return jsonify({

            "status": "error",

            "message": "Image size must not exceed 8 MB."

        }), 413


    return app
