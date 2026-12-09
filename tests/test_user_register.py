from app.services.user_service import validate_name

def test_validate_name():
    result = validate_name("Mahima Thakur")
    assert result == True

def test_empty_name():
    result = validate_name("")
    assert result is False

def test_invalid_name():

    result = validate_name(123)
    assert result is False