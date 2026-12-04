import json
from typing import List

from fastapi import HTTPException
from starlette import status
import os
import datetime

path = os.path.join(os.path.dirname(__file__), "data", "04-01_library_testdata_v2.json")

DATEFORMAT = "%Y-%m-%dT%H:%M:%SZ"

with open(path, "r", encoding="utf-8") as file:
    data = json.load(file)

def save():
    with open(path, "w", encoding="utf-8") as file_r:
        json.dump(data, file_r, indent=4, ensure_ascii=False)

# --- Books ---

def get_all_books():
    return data["books"]

def get_book_by_id(book_id: int):
    books_match = [book for book in data["books"] if book["id"] == book_id]
    return books_match[0] if books_match else None

def get_id_for_next_book() -> int:
    # Source - https://stackoverflow.com/a/55077886
    # Posted by Taimoor Ali
    # Retrieved 2026-11-17, License - CC BY-SA 4.0
    max_id = max(data["books"], key=lambda i: i['id'])['id']
    return int(max_id)+1

def add_book(book_dict: dict):
    try:
        data["books"].append(book_dict)
        save()
        return book_dict
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to add Book.\nMore Details: {e}")

def delete_book(book_id: int):
    book = get_book_by_id(book_id)

    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    try:
        data["books"] = [book for book in data["books"] if book["id"] != book_id]
        save()
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to delete Book.\nMore Details: {e}")

# --- Loans ---

def get_all_loans():
    return data["loans"]

def get_loan_by_id(loan_id: int):
    loans_match = [loan for loan in data["loans"] if loan["id"] == loan_id]
    return loans_match[0] if loans_match else None

def get_id_for_next_loan() -> int:
    # Source - https://stackoverflow.com/a/55077886
    # Posted by Taimoor Ali
    # Retrieved 2026-11-17, License - CC BY-SA 4.0
    max_id = max(data["loans"], key=lambda i: i['id'])['id']
    return int(max_id)+1

def add_loan(loan_dict: dict):
    try:
        data["loans"].append(loan_dict)

        book = get_book_by_id(loan_dict["bookId"])
        book["isAvailable"] = False
        save()
        return loan_dict
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to add loan.\nMore Details: {e}")

def return_book(loan_id: int):
    loan = get_loan_by_id(loan_id)

    if loan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Loan with id does not exist.")
    if loan["status"] == "RETURNED":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Book is already returned.")

    try:
        changed_book_id = None

        changed_book_id = loan["bookId"]
        loan["status"] = "RETURNED"
        loan["returnedAt"] = datetime.datetime.now(datetime.timezone.utc).strftime(DATEFORMAT)

        book = get_book_by_id(changed_book_id)

        if book:
            book["isAvailable"] = True
        save()
        return loan
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to return book.\nMore Details: {e}")

def delete_loan(loan_id: int):
    loan = get_loan_by_id(loan_id)

    if loan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")

    try:
        data["loans"] = [loan for loan in data["loans"] if loan["id"] != loan_id]
        save()
        return loan
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to delete loan.\nMore Details: {e}")
