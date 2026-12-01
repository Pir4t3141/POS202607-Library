import json
from fastapi import HTTPException
from starlette import status

with open("./data/04-01_library_testdata_v2.json", "r") as file:
    data = json.load(file)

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
        with open("data/04-01_library_testdata_v2.json", "w") as file_r:
            json.dump(data, file_r, indent=4)
            return HTTPException(status_code=status.HTTP_201_CREATED, detail="Book Added")
    except Exception as e:
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to add Book.\nMore Details: {e}")

def delete_book(book_id: int) -> HTTPException:
    book = get_book_by_id(book_id)

    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

    try:
        data["books"] = [book for book in data["books"] if book["id"] != book_id]
        with open("data/04-01_library_testdata_v2.json", "w") as file_r:
            json.dump(data, file_r, indent=4)
            return HTTPException(status_code=status.HTTP_201_CREATED, detail="Book deleted")
    except Exception as e:
        return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Failed to delete Book.\nMore Details: {e}")
    """
        if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="book not found")

    self.db.delete(book)
    self.db.commit()

    raise HTTPException(status_code=status.HTTP_200_OK, detail="book deleted")
    """