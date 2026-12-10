from flask import current_app
from sqlalchemy import false
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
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


'''def validate_name(name):
    if not name:
        return False
    if not isinstance(name, str):
        return False

    return True
'''

def save_file(file, allowed_extensions, required=False):

    if file is None or not file.filename:
        if required:
            raise FileDoesNotExistException(
                "Required file is missing"
            )
        return None

    filename = secure_filename(file.filename)

    if not filename or '.' not in filename:
        raise InvalidRegistrationException(
            "Upload correct file format"
        )

    extension = filename.rsplit('.', 1)[1].lower()

    if extension not in allowed_extensions:
        raise InvalidRegistrationException(
            f"Invalid file format. Allowed formats: {allowed_extensions}"
        )

    unique_filename = f"{uuid.uuid4().hex}.{extension}"

    upload_folder = current_app.config["UPLOAD_FOLDER"]

    os.makedirs(upload_folder, exist_ok=True)

    file_path = os.path.join(
        upload_folder,
        unique_filename
    )

    file.save(file_path)

    return unique_filename


def remove_saved_files(upload_folder, filenames):
    for filename in filenames:
        file_path = os.path.join(upload_folder, filename)
        if os.path.exists(file_path):
            os.remove(file_path)


def register_user(name, email, password, file, about_yourself, video, audio):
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
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    saved_files = []
    try:
        profile_pic = save_file(file, {'png', 'jpg', 'jpeg'}, True)
        saved_files.append(profile_pic)
        about_yourself_file = save_file(about_yourself, {'txt'}, True)
        saved_files.append(about_yourself_file)
        video_file = save_file(video, {'mp4', 'avi'}, True)
        saved_files.append(video_file)
        audio_file = save_file(audio, {'mp3', 'oga'}, True)
        saved_files.append(audio_file)

        user = User(
            name=name.strip(),
            email=email.strip(),
            password=generate_password_hash(password),
            profile_pic=profile_pic,
            about_yourself=about_yourself_file,
            video=video_file,
            audio=audio_file
        )

        db.session.add(user)
        db.session.commit()
        return user
    except IntegrityError as er:
        db.session.rollback()
        remove_saved_files(upload_folder, saved_files)
        raise EmailExistsException(
            "Email already registered"
        ) from er
    except Exception:
        db.session.rollback()
        remove_saved_files(upload_folder, saved_files)
        raise


'''def login_user(email, password):
    if (
            not isinstance(email, str)
            or not email.strip()
            or not isinstance(password, str)
            or not password.strip()
    ):
        raise InvalidCredentialsException("Email and password are required")

    user = User.query.filter_by(email=email.strip()).first()
    if user is None or not check_password_hash(user.password, password):
        raise InvalidCredentialsException("Invalid email or password")

    return user
'''


def process_image(file, file_path, extension):

    try:
        with warnings.catch_warnings():
            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            # Open image
            image = Image.open(file.stream)

            width, height = image.size

            MAX_WIDTH = 5000
            MAX_HEIGHT = 5000
            MAX_PIXELS = 20_000_000

            if (
                width > MAX_WIDTH
                or height > MAX_HEIGHT
                or width * height > MAX_PIXELS
            ):
                raise InvalidRegistrationException(
                    "Image dimensions or pixel count exceed the limit"
                )

            # Verify image
            image.verify()

            # Reopen image
            file.stream.seek(0)

            image = Image.open(file.stream)

            # Decode image
            image.load()

            # Re-encode image
            if extension in {"jpg", "jpeg"}:
                image = image.convert("RGB")

                image.save(
                    file_path,
                    format="JPEG",
                    quality=85,
                    optimize=True
                )

            else:
                image = image.convert("RGBA")

                image.save(
                    file_path,
                    format="PNG",
                    optimize=True
                )

    except InvalidFileException:
        raise

    except (
        UnidentifiedImageError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
        OSError
    ) as er:

        raise InvalidRegistrationException(
            "Invalid or unsafe image file"
        ) from er
