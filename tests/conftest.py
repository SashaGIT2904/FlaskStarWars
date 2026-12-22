import pytest

from app import create_app
from models import db
from seed import seed


@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "JWT_SECRET_KEY": "only-for-tests-0123456789-0123456789",
    })
    with app.app_context():
        db.create_all()
        seed()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


@pytest.fixture
def login(client):
    def _login(email="leia@example.com", password="alderaan-1977"):
        credentials = {"email": email, "password": password}
        client.post("/auth/register", json=credentials)
        token = client.post("/auth/login", json=credentials).json
        return {"Authorization": f"Bearer {token['access_token']}"}
    return _login
