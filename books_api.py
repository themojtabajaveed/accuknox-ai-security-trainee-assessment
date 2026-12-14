"""Task 1: fetch books from a REST API, store them in SQLite, and display them.

Assumption: Open Library's public search API is used as the book source because it
needs no key and returns title, authors and first publish year. Any endpoint that
returns the same shape can be passed with --url.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import urllib.parse
import urllib.request
from typing import Any, Iterable


def fetch_books(query: str, limit: int = 20, url: str | None = None, timeout: int = 30) -> list[dict[str, Any]]:
    if url is None:
        url = "https://openlibrary.org/search.json?" + urllib.parse.urlencode({"q": query, "limit": limit})
    with urllib.request.urlopen(url, timeout=timeout) as response:  # noqa: S310 - fixed https URL
        payload = json.loads(response.read().decode("utf-8"))
    books = []
    for doc in payload.get("docs", [])[:limit]:
        authors = doc.get("author_name") or []
        books.append(
            {
                "title": doc.get("title", ""),
                "author": authors[0] if authors else "",
                "publication_year": doc.get("first_publish_year"),
            }
        )
    return books


def store_books(books: Iterable[dict[str, Any]], db_path: str) -> int:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS books ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "title TEXT NOT NULL,"
            "author TEXT,"
            "publication_year INTEGER)"
        )
        rows = [(b["title"], b.get("author", ""), b.get("publication_year")) for b in books]
        conn.executemany("INSERT INTO books (title, author, publication_year) VALUES (?, ?, ?)", rows)
        return len(rows)


def read_books(db_path: str) -> list[tuple]:
    with sqlite3.connect(db_path) as conn:
        return conn.execute("SELECT title, author, publication_year FROM books ORDER BY id").fetchall()


def display(rows: list[tuple]) -> None:
    if not rows:
        print("No books stored.")
        return
    print(f"{'TITLE':60} {'AUTHOR':25} YEAR")
    for title, author, year in rows:
        print(f"{title[:60]:60} {str(author)[:25]:25} {year if year else ''}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch books, store them in SQLite, display them.")
    parser.add_argument("query", nargs="?", default="python programming")
    parser.add_argument("--db", default="books.db")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--url", default=None, help="Override the API endpoint")
    args = parser.parse_args()
    books = fetch_books(args.query, args.limit, args.url)
    stored = store_books(books, args.db)
    print(f"Stored {stored} books in {args.db}\n")
    display(read_books(args.db))


if __name__ == "__main__":
    main()
