import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import books_api  # noqa: E402

FIXTURE = {
    "docs": [
        {"title": "Automate the Boring Stuff", "author_name": ["Al Sweigart"], "first_publish_year": 2015},
        {"title": "Fluent Python", "author_name": ["Luciano Ramalho"], "first_publish_year": 2015},
        {"title": "No Author Book"},
    ]
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        body = json.dumps(FIXTURE).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class BooksApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/books.json"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_fetch_maps_fields_and_handles_missing_author(self):
        books = books_api.fetch_books("python", url=self.url)
        self.assertEqual(len(books), 3)
        self.assertEqual(books[0]["title"], "Automate the Boring Stuff")
        self.assertEqual(books[0]["author"], "Al Sweigart")
        self.assertEqual(books[0]["publication_year"], 2015)
        self.assertEqual(books[2]["author"], "")

    def test_store_and_read_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = os.path.join(tmp, "books.db")
            books = books_api.fetch_books("python", url=self.url)
            self.assertEqual(books_api.store_books(books, db), 3)
            rows = books_api.read_books(db)
            self.assertEqual(len(rows), 3)
            self.assertEqual(rows[1][0], "Fluent Python")

    def test_storing_twice_appends_rather_than_replaces(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = os.path.join(tmp, "books.db")
            books = books_api.fetch_books("python", url=self.url)
            books_api.store_books(books, db)
            books_api.store_books(books, db)
            self.assertEqual(len(books_api.read_books(db)), 6)


if __name__ == "__main__":
    unittest.main()
