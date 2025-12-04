from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from starlette import status

from database import session_local
from models.book import Book
from schemas.book import RequestBook
from routers.auth import get_current_user

router = APIRouter(
    prefix='/books',
    tags=['books']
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


# Defines a dependency that provides JWT authentication to routes
user_dep = Annotated[dict, Depends(get_current_user)]


# Retrieve list of all books
@router.get('/', status_code=status.HTTP_200_OK)
async def list_books(session: session_dep, user: user_dep):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail='Unauthorized user')
    return session.query(Book).filter(Book.owner_id == user.get('id')).all()


# Retrieve a single book by its ID
@router.get('/{book_id}', status_code=status.HTTP_200_OK)
async def retrieve_book(session: session_dep, user: user_dep, book_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail='Unauthorized user')
    book = session.query(Book).filter(Book.id == book_id).filter(
        Book.owner_id == user.get('id')).first()
    if book is not None:
        return book
    raise HTTPException(status_code=404, detail='Book not found')


# Create a new book entry
@router.post('/create-book', status_code=status.HTTP_201_CREATED)
async def create_book(session: session_dep, user: user_dep, book_request: RequestBook):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail='Unauthorized user')
    new_book = Book(**book_request.model_dump(), owner_id=user.get('id'))
    session.add(new_book)
    session.commit()


# Update an existing book by its ID
@router.put('/{book_id}', status_code=status.HTTP_204_NO_CONTENT)
async def update_book(session: session_dep, user: user_dep, update_book: RequestBook, book_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail='Unauthorized user')
    book = session.query(Book).filter(Book.id == book_id).filter(
        Book.owner_id == user.get('id')).first()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    book.title = update_book.title
    book.author = update_book.author
    book.description = update_book.description
    book.publish_year = update_book.publish_year
    session.add(book)
    session.commit()


# Delete a book by its ID
@router.delete('/{book_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(session: session_dep, user: user_dep, book_id: int = Path(gt=0)):
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail='Unauthorized user')
    book = session.query(Book).filter(Book.id == book_id).filter(
        Book.owner_id == user.get('id')).first()
    if book is None:
        raise HTTPException(status_code=404, detail='Book not found')
    session.query(Book).filter(Book.id == book_id).filter(
        Book.owner_id == user.get('id')).delete()
    session.commit()
