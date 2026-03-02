from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from models import init_db, create_tables
from utils.logger import setup_logging, logger


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    setup_logging()
    CORS(app, origins=["http://localhost:3000"])
    init_db(app.config)

    from routes.auth import auth_bp
    from routes.leave import leave_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(leave_bp, url_prefix="/leave")

    @app.get("/")
    def health():
        return jsonify({"status": "ok", "service": "FlowLeave API"}), 200

    @app.errorhandler(Exception)
    def handle_unexpected_error(e):
        logger.error("unhandled_exception", error=str(e), error_type=type(e).__name__)
        return jsonify({"error": "An unexpected error occurred"}), 500

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"error": "Method not allowed"}), 405

    with app.app_context():
        create_tables()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
