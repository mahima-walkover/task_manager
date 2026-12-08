import os
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy


db=  SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:root@localhost:3306/task_manager"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = True
   # app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
    app.config["UPLOAD_FOLDER"]=os.path.join(app.root_path,"uploads")
    db.init_app(app)

    from app.models.user import User
    from app.exceptions.custom_exceptions import InvalidRegistrationException,EmailExistsException,FileDoesNotExistException,InvalidCredentialsException
    from app.controllers.user_controller import user_bp
    @app.errorhandler(InvalidRegistrationException)
    def invalid_registration_exception(er):
        return jsonify({"message": str(er)}), 400

    @app.errorhandler(EmailExistsException)
    def email_exists_exception(er):
        return jsonify({"message": str(er)}), 409

    @app.errorhandler(FileDoesNotExistException)
    def file_does_not_exist(er):
        return jsonify({"message": str(er)}), 404

    @app.errorhandler(InvalidCredentialsException)
    def invalid_credentials_exception(er):
        return jsonify({"message": str(er)}), 401
    app.register_blueprint(user_bp)

    with app.app_context():
        db.create_all()

    return app