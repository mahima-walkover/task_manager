from flask import current_app
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash,check_password_hash
from sqlalchemy.exc import IntegrityError

import os
import uuid

from app import db
from app.models.user import User

from app.exceptions import (
    InvalidRegistrationException,
    EmailExistsException,
    FileDoesNotExistException,
    InvalidCredentialsException
)

def save_file(file,allowed_extensions,required=False):
    if file is None or not file.filename:
        if required:
            raise FileDoesNotExistException("Profile picture is required")
        return None

    filename = secure_filename(file.filename)
    if not  filename or '.' not in filename:
        raise InvalidRegistrationException("upload correct file format")


    extension = filename.rsplit('.', 1)[1].lower()

    if extension not in allowed_extensions:
        raise InvalidRegistrationException(f"Invalid profile picture format:{allowed_extensions}")

    unique_filename = f"{uuid.uuid4().hex}.{extension}"
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)
    file_path = os.path.join(upload_folder, unique_filename)

    file.save(file_path)

    return unique_filename


def register_user(name, email, password, file,about_yourself,video,audio):
    if (
            not isinstance(name, str)
            or not name.strip()
            or not isinstance(email, str)
            or not email.strip()
            or not isinstance(password, str)
            or not password.strip()
    ):
        raise InvalidRegistrationException(
            "Name, email and password are required"
        )
    if file is None or not file.filename:
        raise FileDoesNotExistException(
            "Profile picture is required"
        )

    filename = secure_filename(file.filename)

    if '.' not in filename:
        raise InvalidRegistrationException(
            "Invalid profile picture format"
        )

    extension = filename.rsplit('.', 1)[1].lower()

    allowed_extensions = {'png', 'jpg', 'jpeg'}

    if extension not in allowed_extensions:
        raise InvalidRegistrationException(
            "Only png, jpg and jpeg files are allowed"
        )

    unique_filename = f"{uuid.uuid4().hex}.{extension}"

    upload_folder = current_app.config["UPLOAD_FOLDER"]

    os.makedirs(upload_folder, exist_ok=True)

    file_path = os.path.join(
        upload_folder,
        unique_filename
    )

    file.save(file_path)


    user = User(
        name=name.strip(),
        email=email.strip(),
        password=generate_password_hash(password),
        profile_pic=unique_filename
    )

    db.session.add(user)

    try:
        db.session.commit()

    except IntegrityError as er:
        db.session.rollback()

        if os.path.exists(file_path):
            os.remove(file_path)

        raise EmailExistsException(
            "Email already registered"
        ) from er

    return user
'''
def login_user(email,password):
    if(
            not isinstance(email,str)
            or not email.strip()
            or not isinstance(password,str)
            or not password.strip()
    ):
        raise InvalidCredentialsException("Email and password are required")

    user =User.query.filter_by(email=email.strip).first()
    password_is_valid = check_password_hash(user.password,password)

    if not password_is_valid:

        raise InvalidCredentialsException("invalid password")

    return user
'''