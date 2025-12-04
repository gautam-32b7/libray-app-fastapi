from pydantic import BaseModel


# Pydantic: book data schema for request
class RequestBook(BaseModel):
    id: int | None = None
    title: str
    author: str
    description: str
    publish_year: int

    model_config = {
        'json_schema_extra': {
            'example': {
                'title': 'Harry Potter',
                'author': 'J.K.Rowling',
                'description': 'Lorem ipsum dolor',
                'publish_year': 1997
            }
        }
    }
