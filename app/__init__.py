from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app():

    app = Flask(__name__)

    # ==================================
    # Configuration
    # ==================================

    app.config["SECRET_KEY"] = "supersecretkey"

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///employees.db"

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # ==================================
    # Initialize Extensions
    # ==================================

    db.init_app(app)

    # ==================================
    # Import Models
    # ==================================

    from app.models import User, Employee

    # ==================================
    # Register Blueprints
    # ==================================

    from app.auth.routes import auth_bp
    from app.employee.routes import employee_bp
    from app.admin.routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(admin_bp)

    # ==================================
    # Create Database
    # ==================================

    with app.app_context():
        db.create_all()

    return app