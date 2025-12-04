from sqlalchemy import Column, Integer, String, ForeignKey

from database import Base


# SQLAlchemy model representing a book in the database
class Book(Base):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    author = Column(String)
    description = Column(String)
    publish_year = Column(Integer)
    owner_id = Column(Integer, ForeignKey('users.id'))
