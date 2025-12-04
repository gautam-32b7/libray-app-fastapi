from fastapi import FastAPI
from starlette import status

from database import engine
from models import book
from routers import books, auth

app = FastAPI()

book.Base.metadata.create_all(bind=engine)


# Healthy endpoint (For testing purpose)
@app.get('/healthy', status_code=status.HTTP_200_OK)
def health_check():
    return {'status': 'healthy'}


app.include_router(books.router)
app.include_router(auth.router)
