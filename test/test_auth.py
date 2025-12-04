from datetime import timedelta

from fastapi.testclient import TestClient
from starlette import status
from passlib.context import CryptContext
from jose import jwt, JWTError

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

import pytest

from database import Base
from models.user import User
from main import app
from config import SECRET_KEY, ALGORITHM
from routers.books import get_session
from routers.auth import get_current_user, authenticate_user, create_access_token


DATABASE_URL = 'sqlite:///./test_db.db'

engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False})

testing_session_local = sessionmaker(
    autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


# Override get session
def override_get_session():
    session = testing_session_local()
    try:
        yield session
    finally:
        session.close()


# Override get_current_user
# def override_get_current_user():
#     return {'id': 1, 'username': 'john_doe'}


# Password hashing configuration using bcrypt
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


@pytest.fixture
def test_user():
    user_model = User(
        full_name='John Doe',
        username='john_doe',
        email='john_doe@hotmail.com',
        password_hash=bcrypt_context.hash('test_123')
    )
    db = testing_session_local()
    db.add(user_model)
    db.commit()

    # After the test runs, delete all books to reset the database
    yield user_model
    with engine.connect() as connection:
        connection.execute(text('DELETE FROM users;'))
        connection.commit()


# ---------- TESTS ----------

app.dependency_overrides[get_session] = override_get_session

client = TestClient(app)


# Test: Authenticate a user by verifying the provided username and password
def test_authenticate_user(test_user):
    db = testing_session_local()
    user = authenticate_user(test_user.username, 'test_123', db)
    assert user is not None


# Test: Authenticate a user -> invalid username
def test_authenticate_user_invalid_username(test_user):
    db = testing_session_local()
    user = authenticate_user('wrong_username', 'test_123', db)
    assert user is False


# Test: Authenticate a user -> invalid password
def test_authenticate_user_invalid_password(test_user):
    db = testing_session_local()
    user = authenticate_user(test_user.username, '123_test', db)
    assert user is False


# Test: Generate a JWT access token
def test_create_access_token():
    id = 1
    username = 'john_doe'
    access_token_expires = timedelta(minutes=30)
    token = create_access_token(id, username, access_token_expires)
    payload = jwt.decode(token, SECRET_KEY, algorithms=ALGORITHM)
    assert payload['id'] == id
    assert payload['sub'] == 'john_doe'


# Test: Get current useer
@pytest.mark.asyncio
async def test_get_current_user():
    encode = {'id': 1, 'sub': 'john_doe'}
    token = jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)
    user = await get_current_user(token=token)
    assert user == {'id': 1, 'username': 'john_doe'}
