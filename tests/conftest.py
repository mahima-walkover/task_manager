import pytest
from app import create_app

@pytest.fixture
def app(tmp_path):
    app= create_app()
    app.config["TESTING"] = True

    app.config["UPLOAD_FOLDER"]=str(tmp_path / "uploads")

    yield app

@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def app_context():
    with app.app_context():
        yield