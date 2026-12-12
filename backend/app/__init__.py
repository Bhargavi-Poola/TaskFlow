from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
from flask_bcrypt import Bcrypt
from config import Config

db = SQLAlchemy()
migrate = Migrate()
bcrypt = Bcrypt()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    CORS(app)

    from app.models import User, Task
    from app.routes.auth import auth_bp
    from app.routes.tasks import tasks_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasks_bp)
    @app.route("/")
    def home():
        return jsonify({
            "message": "Welcome to TaskFlow API",
            "status": "Running"
        })

    @app.route("/health")
    def health():
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify({
                "status": "healthy",
                "database": "connected"
            }), 200
        except Exception as error:
            db.session.rollback()
            return jsonify({
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(error)
            }), 500

    return app