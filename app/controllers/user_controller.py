from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
from sqlalchemy.exc import IntegrityError

import os
import uuid
from app import db
from app.models.user import User
from app.exceptions import (
    InvalidRegistrationException,
    EmailExistsException,
    FileDoesNotExistException,
)
from app.view.user_view import register_view,login_success_response
from app.services.user_service import register_user

user_bp = Blueprint("user",__name__)



@user_bp.route('/register', methods=['POST'])
def register():

    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')


    file = request.files.get('file')
    about_yourself = request.files.get('about_yourself')
    video = request.files.get('video')
    audio = request.files.get('audio')


    user = register_user(
        name,
        email,
        password,
        file,
        about_yourself,
        video,
        audio
    )


    return register_view(user)
'''
@user_bp.route('/login', methods=['POST'])
def login():
    email = request.form.get('email')
    password = request.form.get('password')

    user = login_user(email, password)
    return login_success_response(user)
'''