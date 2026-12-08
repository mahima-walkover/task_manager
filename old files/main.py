from flask import Flask, request, jsonify , send_from_directory,blueprints
from werkzeug.utils import secure_filename
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash
import os
import uuid

from models import User, db
from exception import *

app = Flask(__name__)
app.config["upload_folder"] = "uploads"
os.makedirs(app.config['upload_folder'], exist_ok=True)

app.config['SQLALCHEMY_DATABASE_URI'] = (
    "mysql+pymysql://root:root@localhost:3306/task_manager"
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024
db.init_app(app)

@app.errorhandler(InvalidRegistrationException)
def invalid_registration_exception(er):
    return jsonify({'message':str(er)}), 400

@app.errorhandler(EmailExistsException)
def email_exists_exception(er):
    return jsonify({'message':str(er)}), 409

@app.errorhandler(FileDoesNotExistException)
def file_does_not_exists(er):
    return jsonify({'message':str(er)}), 404


@app.route("/uploads",methods=["POST"])
def upload_file():
    file = request.files['file']
    file.save(os.path.join(app.config['upload_folder'], file.filename))
    return {"message":"uploaded successfully", "filename":file.filename}

@app.route('/register', methods=['POST'])
def register():
   # data = request.get_json(silent=True)
    #if not isinstance(data, dict):
     #   return jsonify({'message': 'Request body must be a JSON object'}), 400

    name = request.form.get('name')
    email = request.form.get('email')
    password =request.form.get('password')
    file = request.files.get('file')
    if (
        not isinstance(name, str)
        or not name.strip()
        or not isinstance(email, str)
        or not email.strip()
        or not isinstance(password, str)
        or not password.strip()
    ):
        raise InvalidRegistrationException("name ,email and password must be valid nad not empty")

    if file is None or file.filename == '':
        raise FileDoesNotExistException("does not find file")

    allowed_extensions = {'png', 'jpg', 'jpeg'}

    filename = secure_filename(file.filename)

    if '.' not in filename:
        raise InvalidRegistrationException("Invalid profile picture formate")

    extension = filename.rsplit('.',1)[1].lower()

    if extension not in allowed_extensions:
        raise InvalidRegistrationException("Invalid profile picture formate")

    unique_filename = f"{uuid.uuid4().hex}.{extension}"

    file_path = os.path.join(app.config['upload_folder'],unique_filename)

    file.save(file_path)


    user = User(
        name=name.strip(),
        email=email.strip(),
        password=generate_password_hash(password),
        profile_pic=file_path

    )
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError as er :
        db.session.rollback()
        if os.path.exists(file_path):
            os.remove(file_path)
        raise EmailExistsException("Email already register") from er
     #   return jsonify({'message': 'An account with this email already exists'}), 409

    return jsonify({
        'message': 'success registration',
        'data': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
        },
    }), 201




with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(port=5000)