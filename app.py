import os

from flask import Flask, request
from pymongo import MongoClient
from bson import ObjectId

app = Flask(__name__)
client = MongoClient(os.environ["MONGO_URI"], serverSelectionTimeoutMS=5000)
books = client["BOOKSTORE"]["books"]


@app.get("/books")
def list_books():
    records = list(books.find())
    for book in records:
        book["_id"] = str(book["_id"])
    return records

@app.post("/books")
def create_book():
    book = request.get_json(silent=True)
    if not isinstance(book, dict):
        return {"error": "Send a JSON object."}, 400

    for field in ("title", "isbn"):
        value = book.get(field)
        if not isinstance(value, str) or not value.strip():
            return {"error": f"{field} is required."}, 400

    book.pop("_id", None)
    result = books.insert_one(book)
    book["_id"] = str(result.inserted_id)

    return book, 201

@app.patch("/books/<book_id>")
def update_book_price(book_id):
    if not ObjectId.is_valid(book_id):
        return {"error": "Invalid book ID."}, 400

    data = request.get_json(silent=True)
    price = data.get("price") if isinstance(data, dict) else None

    if type(price) not in (int, float) or not 0 <= price < float("inf"):
        return {"error": "Price must be a non-negative number."}, 400

    result = books.update_one(
        {"_id": ObjectId(book_id)},
        {"$set": {"price": price}},
    )

    if result.matched_count == 0:
        return {"error": "Book not found."}, 404

    return {"_id": book_id, "price": price}, 200


@app.delete("/books/<book_id>")
def delete_book(book_id):
    if not ObjectId.is_valid(book_id):
        return {"error": "Invalid book ID."}, 400

    result = books.delete_one({"_id": ObjectId(book_id)})

    if result.deleted_count == 0:
        return {"error": "Book not found."}, 404

    return "", 204