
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
        raise EmailExistsException("Email already register") from er
     #   return jsonify({'message': 'An account with this email already exists'}), 409
        if os.path.exists(file_path):
            os.remove(file_path)
    return jsonify({
        'message': 'success registration',
        'data': {
            'id': user.id,
            'name': user.name,
            'email': user.email,
        },
    }), 201



