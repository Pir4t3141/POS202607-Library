from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from fastapi_restful.cbv import cbv
from pydantic import BaseModel, field_validator, ValidationError, Field
from sqlalchemy import true
from sqlalchemy.orm import Session
from starlette import status

import json_helper
from routers.base import BaseAPI

router = APIRouter(prefix="/books", tags=["Books"])

# Pydentic Schemas

class BookCreate(BaseModel):
    isbn:str = Field(...)
    title:str = Field(...)
    author:str = Field(...)
    publisher:str = Field(...)
    published_year:int = Field(serialization_alias='publishedYear', alias='publishedYear')
    is_available:bool = Field(default=True, serialization_alias='isAvailable', alias='isAvailable', )

    @field_validator('isbn')
    @classmethod
    def check_is_correct_len(cls, value:str):
        if len(value) == 10 or len(value) == 13:
            return value
        else:
            raise ValueError('ISBN must be 10 or 13 digits')

class BookResponse(BookCreate):
    id: int

@cbv(router)
class ItemAPI(BaseAPI):

    # TODO: Change to DB

    @router.get("/", response_model=list[BookResponse])
    def get_books(self, q:str | None = None, isbn:str | None = None, title:str | None = None, author:str | None = None, ):
        books = [BookResponse.model_validate(book, by_alias=True) for book in json_helper.get_all_books()]

        if isbn is not None:
            books = [book for book in books if isbn in book.isbn]

        elif title is not None:
            books = [book for book in books if title.lower() in book.title.lower()]

        elif author is not None:
            books = [book for book in books if author.lower() in book.author.lower()]

        elif q is not None:
            q = q.lower()
            print(q)
            books = [book for book in books if q in book.isbn or q in book.title.lower() or q in book.author.lower()]

        return books

    @router.get("/{id}", response_model=BookResponse)
    def get_book(self, id:int):
        book_json = json_helper.get_book_by_id(id)
        if book_json:
            return BookResponse.model_validate(book_json, by_alias=True)
        else:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    @router.post("/")
    def create_book(self, book:BookCreate):
        book_dict = book.model_dump(by_alias=True)
        book_dict = {"id": json_helper.get_id_for_next_book(), **book_dict}
        raise json_helper.add_book(book_dict)

    @router.delete("/{id}")
    def delete_book(self, id:int):
        raise json_helper.delete_book(id)