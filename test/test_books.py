from fastapi.testclient import TestClient
from starlette import status

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

import pytest

from database import Base
from models.book import Book
from main import app
from routers.books import get_session
from routers.auth import get_current_user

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
def override_get_current_user():
    return {'id': 1, 'username': 'john_doe'}


@pytest.fixture
def test_book():
    book_model = Book(
        title='Harry Potter',
        author='J.K.Rowling',
        description='Lorem ipsum dolor',
        publish_year=1997,
        owner_id=1
    )
    db = testing_session_local()
    db.add(book_model)
    db.commit()

    # After the test runs, delete all books to reset the database
    yield book_model
    with engine.connect() as connection:
        connection.execute(text('DELETE FROM books;'))
        connection.commit()


# ---------- TEST ----------
app.dependency_overrides[get_session] = override_get_session
app.dependency_overrides[get_current_user] = override_get_current_user

client = TestClient(app)


# Test: Retrieve list of all books
def test_list_books(test_book):
    response = client.get('/books/')
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == [{'id': 1, 'title': 'Harry Potter', 'author': 'J.K.Rowling',
                                'description': 'Lorem ipsum dolor', 'publish_year': 1997, 'owner_id': 1}]


# Test: Retrieve a single book by its ID
def test_retrieve_book(test_book):
    response = client.get('/books/1')
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'id': 1, 'title': 'Harry Potter', 'author': 'J.K.Rowling',
                               'description': 'Lorem ipsum dolor', 'publish_year': 1997, 'owner_id': 1}


# Test: Retrieve a single book by its ID (Not Found)
def test_retrieve_book_not_found(test_book):
    response = client.get('/books/999')
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {'detail': 'Book not found'}


# Test: Create a new book
def test_create_book(test_book):
    new_book = {
        'title': 'Atomic Habits',
        'author': 'James Clear',
        'description': 'Lorem ipsum dolor',
        'publish_year': 2018,
    }
    response = client.post('/books/create-book', json=new_book)
    assert response.status_code == status.HTTP_201_CREATED
    db = testing_session_local()
    book_model = db.query(Book).filter(Book.id == 2).first()
    assert book_model.title == 'Atomic Habits'
    assert book_model.author == 'James Clear'
    assert book_model.description == 'Lorem ipsum dolor'
    assert book_model.publish_year == 2018


# Test: Update an existing book by its ID
def test_update_book(test_book):
    update_book = {
        'title': 'Harry Potter and the Chamber of Secrets',
        'author': 'J.K.Rowling',
        'description': 'Lorem ipsum dolor',
        'publish_year': 1998
    }
    response = client.put('/books/1', json=update_book)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = testing_session_local()
    book_model = db.query(Book).filter(Book.id == 1).first()
    assert book_model.title == 'Harry Potter and the Chamber of Secrets'
    assert book_model.publish_year == 1998


# Test: Update an existing book by its ID (Not Found)
def test_update_book_not_found(test_book):
    update_book = {
        'title': 'Harry Potter and the Chamber of Secrets',
        'author': 'J.K.Rowling',
        'description': 'Lorem ipsum dolor',
        'publish_year': 1998
    }
    response = client.put('/books/999', json=update_book)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {'detail': 'Book not found'}


# Test: Delete a book by its ID
def test_delete_book(test_book):
    response = client.delete('/books/1')
    assert response.status_code == status.HTTP_204_NO_CONTENT
    db = testing_session_local()
    model = db.query(Book).filter(Book.id == 1).first()
    assert model is None


# Test: Delete a book by its ID (Not Found)
def test_delete_book_not_found(test_book):
    response = client.delete('/books/999')
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == {'detail': 'Book not found'}
