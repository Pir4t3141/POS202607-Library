import json
from typing import List

from fastapi import HTTPException
from starlette import status

with open("./data/04-01_library_testdata_v2.json", "r", encoding="utf-8") as file:
    data = json.load(file)

# --- Books ---

def get_all_books():
    return data["books"]

def get_book_by_id(book_id: int):
    books_match = [book for book in data["books"] if book["id"] == book_id]
    return books_match[0] if books_match else None

def get_books_matching_title(title: str):
    return data["books"].where("title")

def get_id_for_next_book() -> int:
    # Source - https://stackoverflow.com/a/55077886
    # Posted by Taimoor Ali
    # Retrieved 2026-11-17, License - CC BY-SA 4.0
    max_id = max(data["books"], key=lambda i: i['id'])['id']
    return int(max_id)+1

def add_book(book_dict: dict) -> HTTPException:
    try:
        data["books"].append(book_dict)
        with open("data/04-01_library_testdata_v2.json", "w", encoding="utf-8") as file_r:
            json.dump(data, file_r, indent=4, ensure_ascii=False)
            return HTTPException(status_code=status.HTTP_201_CREATED, detail="Book Added")
    except Exception as e:
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to add Book.\nMore Details: {e}")

def delete_book(book_id: int) -> HTTPException:
    book = get_book_by_id(book_id)

    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    try:
        data["books"] = [book for book in data["books"] if book["id"] != book_id]
        with open("data/04-01_library_testdata_v2.json", "w", encoding="utf-8") as file_r:
            json.dump(data, file_r, indent=4, ensure_ascii=False)
            return HTTPException(status_code=status.HTTP_201_CREATED, detail="Book deleted")
    except Exception as e:
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to delete Book.\nMore Details: {e}")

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

def add_loan(loan_dict: dict) -> HTTPException:
    try:
        data["loans"].append(loan_dict)
        with open("data/04-01_library_testdata_v2.json", "w", encoding="utf-8") as file_r:
            for book in data["books"]:
                if book["id"] == loan_dict["bookId"]:
                    book["isAvailable"] = False

            json.dump(data, file_r, indent=4, ensure_ascii=False)

            return HTTPException(status_code=status.HTTP_201_CREATED, detail=f"Loan Added with id {loan_dict["id"]}")
    except Exception as e:
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to add loan.\nMore Details: {e}")

def return_book(loan_id: int) -> HTTPException:
    try:
        if get_loan_by_id(loan_id) is None:
            return HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"Loan with id does not exist\nMore Details: {e}")
        changed_book_id = None

        for loan in data["loans"]:
            if loan["id"] == loan_id:
                changed_book_id = loan["bookId"]
                loan["status"] = "RETURNED"

        for book in data["books"]:
            if book["id"] == changed_book_id:
                book["isAvailable"] = True

        with open("data/04-01_library_testdata_v2.json", "w", encoding="utf-8") as file_r:
            json.dump(data, file_r, indent=4, ensure_ascii=False)
            return HTTPException(status_code=status.HTTP_201_CREATED, detail="Book was returned")
    except Exception as e:
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to return book.\nMore Details: {e}")

def delete_loan(loan_id: int) -> HTTPException:
    loan = get_loan_by_id(loan_id)

    if loan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")

    try:
        data["loans"] = [loan for loan in data["loans"] if loan["id"] != loan_id]
        with open("data/04-01_library_testdata_v2.json", "w", encoding="utf-8") as file_r:
            json.dump(data, file_r, indent=4, ensure_ascii=False)
            return HTTPException(status_code=status.HTTP_201_CREATED, detail="Loan deleted")
    except Exception as e:
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to delete loan.\nMore Details: {e}")
