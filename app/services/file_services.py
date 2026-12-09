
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
