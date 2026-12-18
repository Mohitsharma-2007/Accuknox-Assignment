# Fetches book records from Open Library and saves them into a local SQLite DB.
# Note: using Open Library's public search API here since it doesn't need an API key.

import sqlite3
from pathlib import Path
import requests

API_URL = "https://openlibrary.org/search.json"
DB_PATH = Path(__file__).parent / "books.db"


def get_books(query="computer security", limit=10):
    params = {
        "q": query,
        "limit": limit,
        "fields": "key,title,author_name,first_publish_year",
    }
    resp = requests.get(API_URL, params=params, timeout=15)
    resp.raise_for_status()

    books = []
    for item in resp.json().get("docs", []):
        title = (item.get("title") or "").strip()
        if not title:
            continue
        authors = item.get("author_name") or []
        author = ", ".join(authors[:2]) if authors else "Unknown"
        year = item.get("first_publish_year")
        books.append((item.get("key", title), title, author, year))
    return books


def save_and_print(books):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                work_key TEXT UNIQUE,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                publication_year INTEGER
            )
            """
        )
        conn.executemany(
            """
            INSERT INTO books (work_key, title, author, publication_year)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(work_key) DO UPDATE SET
                title = excluded.title,
                author = excluded.author,
                publication_year = excluded.publication_year
            """,
            books,
        )

        rows = conn.execute(
            "SELECT id, title, author, publication_year FROM books ORDER BY publication_year DESC"
        ).fetchall()

    print(f"\nSaved {len(rows)} books in {DB_PATH.name}:\n")
    print(f"{'ID':<4} | {'Title':<42} | {'Author':<26} | {'Year':>4}")
    print("-" * 85)
    for book_id, title, author, year in rows:
        t = title[:39] + "..." if len(title) > 42 else title
        a = author[:23] + "..." if len(author) > 26 else author
        print(f"{book_id:<4} | {t:<42} | {a:<26} | {year or 'N/A':>4}")


if __name__ == "__main__":
    print("Fetching books from Open Library...")
    books = get_books()
    save_and_print(books)
