import logging
from pathlib import Path
from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge
from config import Config
from app.models import db


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    if not logging.getLogger().handlers:
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        )

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    from app.routes.auth import auth_bp
    from app.routes.resume import resume_bp
    from app.routes.job_description import jd_bp
    from app.routes.analysis import analysis_bp
    from app.routes.recommendations import recommendations_bp
    from app.routes.learning import learning_bp
    from app.routes.report import report_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(jd_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(recommendations_bp)
    app.register_blueprint(learning_bp)
    app.register_blueprint(report_bp)

    @app.route("/api/health", methods=["GET"])
    def health():
        gemini_configured = bool(
            app.config.get("GEMINI_API_KEY")
            and app.config.get("GEMINI_API_KEY") != "your-google-gemini-api-key-here"
        )
        return jsonify(
            {
                "status": "ok",
                "service": "ResumeIQ API",
                "gemini_configured": gemini_configured,
            }
        ), 200

    @app.errorhandler(RequestEntityTooLarge)
    def handle_file_too_large(_err):
        max_mb = round(app.config["MAX_CONTENT_LENGTH"] / (1024 * 1024), 1)
        return (
            jsonify(
                {"error": f"Uploaded file exceeds the maximum allowed size of {max_mb} MB."}
            ),
            413,
        )

    @app.errorhandler(404)
    def handle_not_found(_err):
        return jsonify({"error": "Requested resource was not found."}), 404

    @app.errorhandler(500)
    def handle_server_error(_err):
        return jsonify({"error": "An internal server error occurred."}), 500

    with app.app_context():
        db.create_all()

    return app
