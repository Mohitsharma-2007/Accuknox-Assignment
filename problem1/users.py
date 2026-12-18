# Reads user records from users.csv, checks email format, skips duplicates,
# and inserts valid rows into users.db.

import csv
import re
import sqlite3
from pathlib import Path

CSV_PATH = Path(__file__).parent / "users.csv"
DB_PATH = Path(__file__).parent / "users.db"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def load_users():
    inserted = 0
    skipped = 0
    rejected = 0

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DROP TABLE IF EXISTS users")
        conn.execute(
            """
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                role TEXT NOT NULL
            )
            """
        )

        with CSV_PATH.open(encoding="utf-8-sig", newline="") as f:
            for row_num, row in enumerate(csv.DictReader(f), start=2):
                name = (row.get("name") or "").strip()
                email = (row.get("email") or "").strip().lower()
                role = (row.get("role") or "Member").strip()

                if not name or not EMAIL_RE.match(email):
                    rejected += 1
                    print(f"[REJECT] Row {row_num}: bad email '{email}'")
                    continue

                cur = conn.execute(
                    "INSERT OR IGNORE INTO users (name, email, role) VALUES (?, ?, ?)",
                    (name, email, role),
                )
                if cur.rowcount == 1:
                    inserted += 1
                else:
                    skipped += 1
                    print(f"[SKIP]   Row {row_num}: duplicate email '{email}'")

        rows = conn.execute("SELECT id, name, email, role FROM users ORDER BY id").fetchall()

    print(f"\nDone -> inserted: {inserted}, duplicates skipped: {skipped}, rejected: {rejected}\n")
    print(f"{'ID':<4} | {'Name':<18} | {'Email':<30} | {'Role'}")
    print("-" * 78)
    for uid, name, email, role in rows:
        print(f"{uid:<4} | {name:<18} | {email:<30} | {role}")


if __name__ == "__main__":
    print(f"Importing {CSV_PATH.name} into {DB_PATH.name}...\n")
    load_users()
