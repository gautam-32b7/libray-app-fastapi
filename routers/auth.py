from typing import Annotated
from datetime import timedelta, datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from starlette import status
from passlib.context import CryptContext
from jose import jwt, JWTError

from schemas.user import RequestUser
from database import session_local
from models.user import User
from config import SECRET_KEY, ALGORITHM

router = APIRouter(
    prefix='/auth',
    tags=['auth']
)


# Provide a database session and ensures it's closed after use
def get_session():
    session = session_local()
    try:
        yield session
    finally:
        session.close()


# Defines a dependency that provides a database session to routes
session_dep = Annotated[Session, Depends(get_session)]


# Password hashing configuration using bcrypt
bcrypt_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


# oauth2_bearer
oauth2_bearer = OAuth2PasswordBearer(tokenUrl='/auth/login')


# Authenticate a user by verifying the provided username and password
def authenticate_user(username, password, session):
    user = session.query(User).filter(User.username == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.password_hash):
        return False
    return user


# Generate a JWT access token with user ID, username and expiration
def create_access_token(user_id, username, expires_delta):
    encode = {'sub': username, 'id': user_id}
    expires = datetime.now(timezone.utc) + expires_delta
    encode.update({'exp': expires})
    return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)


# Decode and validate the JWT token to return the current authenticated user
async def get_current_user(token: Annotated[str, Depends(oauth2_bearer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=ALGORITHM)
        user_id = payload.get('id')
        username = payload.get('sub')
        if user_id is None or username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail='Unauthorized user')
        return {'id': user_id, 'username': username}
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail='Unauthorized user')


# Create a new user in the database
@router.post('/new-user', status_code=status.HTTP_201_CREATED)
async def create_user(session: session_dep, request_user: RequestUser):
    try:
        user_model = User(
            full_name=request_user.full_name,
            username=request_user.username,
            email=request_user.email,
            password_hash=bcrypt_context.hash(request_user.password_hash)
        )
        session.add(user_model)
        session.commit()
    except Exception as e:
        session.rollback()  # Without rollback, the DB session becomes invalid after an exception
        raise HTTPException(status_code=400, detail='User already exist')


# User login and return a successful or failure response based on authentication
@router.post('/login')
async def login_for_access_token(session: session_dep, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate_user(form_data.username, form_data.password, session)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail='Wrong username or password')
    access_token_expires = timedelta(minutes=30)
    token = create_access_token(user.id, user.username, access_token_expires)
    return {'access_token': token, 'token_type': 'bearer'}
