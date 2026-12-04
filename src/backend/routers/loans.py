from fastapi import APIRouter, HTTPException
from fastapi.params import Depends
from fastapi_restful.cbv import cbv
from pydantic import BaseModel, field_validator, ValidationError, Field, ValidationInfo
from sqlalchemy import true
from sqlalchemy.orm import Session
from starlette import status
import datetime
from enum import Enum

import json_helper
from routers.base import BaseAPI

router = APIRouter(prefix="/loans", tags=["Loans"])

# Pydentic Schemas

DATEFORMAT = "%Y-%m-%dT%H:%M:%SZ"

class StatusEnum(str, Enum):
    ACTIVE = "ACTIVE"
    RETURNED = "RETURNED"
    OVERDUE = "OVERDUE"

class BaseLoan(BaseModel):
    book_id: int = Field(serialization_alias='bookId', alias='bookId')
    user_id: int = Field(serialization_alias='userId', alias='userId')
    borrowed_at: str = Field(serialization_alias='borrowedAt', alias='borrowedAt')
    due_date: str = Field(serialization_alias='dueDate', alias='dueDate')
    returned_at: str | None = Field(serialization_alias='returnedAt', alias='returnedAt')
    status: StatusEnum = Field(default=StatusEnum.ACTIVE)

    @field_validator('borrowed_at')
    @classmethod
    def check_if_borrowed_at_correct_datetime_format(cls, value: str):
        try:
            datetime.datetime.strptime(value, DATEFORMAT)
            return value
        except:
            raise ValueError(f'borrowed_at date has to be in format of: {DATEFORMAT} (e.g. 2026-10-15T08:00:00Z)')

    @field_validator('due_date')
    @classmethod
    def check_if_due_date_correct_datetime_format(cls, value: str):
        try:
            datetime.datetime.strptime(value, DATEFORMAT)
            return value
        except:
            raise ValueError(f'due_date has to be in format of: {DATEFORMAT} (e.g. 2026-10-15T08:00:00Z)')

    @field_validator('due_date')
    @classmethod
    def check_if_due_date_after_borrowed_at(cls, value: str, info: ValidationInfo):
        borrowed_at_data = info.data.get("borrowed_at")

        if borrowed_at_data:
            borrowed_at_datetime = datetime.datetime.strptime(str(borrowed_at_data), DATEFORMAT)
            due_date_datetime = datetime.datetime.strptime(value, DATEFORMAT)
            if due_date_datetime > borrowed_at_datetime:
                return value
            else:
                raise ValueError('due_date has to be after borrowed_at date.')
        return value

    @field_validator('returned_at')
    @classmethod
    def check_if_returned_at_correct_datetime_format_or_null(cls, value: str | None = None):
        if value is None or value.strip() == "":
            return None
        try:
            datetime.datetime.strptime(value, DATEFORMAT)
            return value
        except:
            raise ValueError(f'returned_at has to be None/null or in format of: {DATEFORMAT} (e.g. 2026-10-15T08:00:00Z)')


class LoanCreate(BaseLoan):
    @field_validator('book_id')
    @classmethod
    def check_if_book_exists(cls, value: int):
        if json_helper.get_book_by_id(value):
            return value
        else:
            raise ValueError('Book with id not found')

class LoanResponse(BaseLoan):
    id: int

@cbv(router)
class LoanAPI(BaseAPI):
    @router.get("/", response_model=list[LoanResponse])
    def get_loans(self):
        loans = [LoanResponse.model_validate(loan, by_alias=True) for loan in json_helper.get_all_loans()]
        return loans
    @router.post("/", status_code=status.HTTP_201_CREATED)
    def create_loan(self, loan:LoanCreate):
        loan_dict = loan.model_dump(by_alias=True)
        loan_dict = {"id": json_helper.get_id_for_next_loan(), **loan_dict}

        book = json_helper.get_book_by_id(loan.book_id)

        if not book["isAvailable"]:
            raise HTTPException(status_code=409, detail="Book already borrowed")

        loan = json_helper.add_loan(loan_dict)

        return loan

    @router.patch("/{id}")
    def return_loan(self, id:int):
        loan = json_helper.return_book(id)

        return loan