## 📚 Personal Library API

A simple FastAPI application that provides **CRUD operations** for managing books, along with **JWT authentication** and basic **testing**.

---

### Features

- Add, view, update and delete books
- User registration and login
- JWT-based authentication
- SQLAlchemy ORM
- Pytest test suite

---

### Installation

1. Clone the project
```
git clone https://github.com/gautam-32b7/libray-app-fastapi.git
cd library-app-fastapi
```

2. Install dependencies
```
pip install -r requirements.txt
```

3. Run the server
```
uvicorn main:app --reload
```

---

### Book Endpoints

- `POST /books/` - Create a book
- `GET /books/` - Get all books
- `GET /books/{book_id}` - Get a book by ID
- `PUT /books{book_id}` - Update a book
- `DELETE /books/{book_id}` - Delete a book

---

### Testing

Run tests using
```
pytest
```