import os
import unittest
from unittest.mock import MagicMock, patch
from bson import ObjectId

os.environ.setdefault("MONGO_URI", "mongodb://localhost:27017")
import app

class BookstoreTest(unittest.TestCase):
    def setUp(self):
        self.client = app.app.test_client()
        self.db = MagicMock()
        self.mock = patch.object(app, "books", self.db)
        self.mock.start()
        self.addCleanup(self.mock.stop)

    def test_list(self):
        oid = ObjectId()
        self.db.find.return_value = [{"_id": oid, "title": "Sample"}]
        response = self.client.get("/books")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json[0]["_id"], str(oid))

    def test_create(self):
        self.db.insert_one.return_value.inserted_id = ObjectId()
        self.assertEqual(self.client.post("/books", json={"title": "Sample", "isbn": "123"}).status_code, 201)
        self.assertEqual(self.client.post("/books", json={}).status_code, 400)

    def test_update(self):
        oid = str(ObjectId())
        self.db.update_one.return_value.matched_count = 1
        self.assertEqual(self.client.patch(f"/books/{oid}", json={"price": 25}).status_code, 200)
        self.assertEqual(self.client.patch(f"/books/{oid}", json={"price": -1}).status_code, 400)
        self.assertEqual(self.client.patch("/books/bad", json={"price": 25}).status_code, 400)

    def test_delete(self):
        oid = str(ObjectId())
        self.db.delete_one.return_value.deleted_count = 1
        self.assertEqual(self.client.delete(f"/books/{oid}").status_code, 204)
        self.db.delete_one.return_value.deleted_count = 0
        self.assertEqual(self.client.delete(f"/books/{oid}").status_code, 404)
