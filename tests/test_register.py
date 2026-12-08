from unittest import TestCase
from unittest.mock import patch

from werkzeug.security import check_password_hash

from models import User, db

with patch.object(db, 'create_all'):
    from main import app

app.config.update(TESTING=True, SQLALCHEMY_DATABASE_URI='sqlite://')


class RegisterTests(TestCase):
    def setUp(self):
        self.app_context = app.app_context()
        self.app_context.push()
        db.drop_all()
        db.create_all()
        self.client = app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_register_persists_user_and_returns_safe_data(self):
        response = self.client.post('/register', json={
            'name': 'Test User',
            'email': 'test@example.com',
            'password': 'secret',
        })

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json['data']['name'], 'Test User')
        self.assertEqual(response.json['data']['email'], 'test@example.com')
        self.assertNotIn('password', response.json['data'])

        user = User.query.one()
        self.assertEqual(user.name, 'Test User')
        self.assertEqual(user.email, 'test@example.com')
        self.assertNotEqual(user.password, 'secret')
        self.assertTrue(check_password_hash(user.password, 'secret'))

    def test_register_rejects_missing_required_fields(self):
        response = self.client.post('/register', json={
            'name': 'Test User',
            'email': 'test@example.com',
        })

        self.assertEqual(response.status_code, 400)
        self.assertEqual(User.query.count(), 0)

    def test_register_rejects_duplicate_email(self):
        payload = {
            'name': 'Test User',
            'email': 'test@example.com',
            'password': 'secret',
        }
        first_response = self.client.post('/register', json=payload)
        duplicate_response = self.client.post('/register', json=payload)

        self.assertEqual(first_response.status_code, 201)
        self.assertEqual(duplicate_response.status_code, 409)
        self.assertEqual(User.query.count(), 1)