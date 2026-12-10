'''from app.services.user_service import validate_name

def test_validate_name():
    result = validate_name("Mahima Thakur")
    assert result == True

def test_empty_name():
    result = validate_name("")
    assert result is False

def test_invalid_name():

    result = validate_name(123)
    assert result is False
'''

import os
from distutils.command.upload import upload
from io import  BytesIO

from werkzeug.datastructures import FileStorage
from werkzeug.security import check_password_hash

from app.services.user_service import register_user
from app import db


def test_register_user_sucess(app,app_context,mocker):
    profile_pic = FileStorage(stream=BytesIO(b"profile image content"),
                filename="profile.jpg")

    about = FileStorage(stream=BytesIO(b"I am python developer"),
                        filename="about.txt")

    video = FileStorage(stream=BytesIO(b"video content"),
                        filename="video.mp4")

    audio = FileStorage(stream=BytesIO(b"audio content"),
                        filename="audio.mp3")

    mock_add = mocker.patch.object(db.session, "add")
    mock_commit = mocker.patch.object(db.session, "commit")

    user = register_user("Mahima Thakur",
                         "mahimathakur@gmail.com",
                         "mahimathakur",
                         profile_pic,
                         about,
                         video,
                         audio)

    assert user.name == "Mahima Thakur"
    assert user.emai1== "mahimathakur@gmail.com"

    assert user.password != "password123"
    assert check_password_hash(user.password, "password123")


    assert user.profile_pic.endswith(".jpg")
    assert user.about.text == ".txt"
    assert user.video.filename == ".mp4"
    assert user.audio.filename == ".mp3"

    upload_folder = app.config["UPLOAD_FOLDER"]

    assert os.path.exists(os.path.join(upload_folder,user.profile_pic))
    assert os.path.exists(os.path.join(upload_folder,user.about))
    assert os.path.exists(os.path.join(upload_folder,user.video))
    assert os.path.exists(os.path.join(upload_folder,user.audio))

    mock_add.assert_called_once_with(user)
    mock_commit.assert_called_once_with()
'''


def test_register_user_with_empty_name():
    with pytest.raises(InvalidRegistrationException):
        register_user(
            name="",
            email="mahima@gmail.com",
            password="123456",
            file=None,
            about_yourself=None,
            video=None,
            audio=None
        )

@pytest.mark.parametrize("name,email,password", [
        ("", "mahima@gmail.com", "123456"),
        ("Mahima", "", "123456"),
        ("Mahima", "mahima@gmail.com", ""),
        ("   ", "mahima@gmail.com", "123456"),
        (123, "mahima@gmail.com", "123456"),
    ])
def test_register_user_with_invalid_input(name,email,password):
    with pytest.raises(InvalidRegistrationException):
        register_user(name=name, email=email, password=password ,file=None, about_yourself=None, video=None, audio=None)



