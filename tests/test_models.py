from app import db
from models import User


def test_user_creation(app):
    user = User(username="alice", email="alice@example.com")
    user.set_password("secret123")
    db.session.add(user)
    db.session.commit()

    assert user.id is not None


def test_password_hashing(app):
    user = User(username="bob", email="bob@example.com")
    user.set_password("mypassword")

    assert user.check_password("mypassword") is True
    assert user.check_password("wrong") is False


def test_password_not_in_plain(app):
    user = User(username="carol", email="carol@example.com")
    user.set_password("mypassword")

    assert "mypassword" not in user.password_hash
