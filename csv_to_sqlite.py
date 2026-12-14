"""Task 3: read a CSV of users and insert the rows into SQLite.

Assumptions: the CSV has a header row with at least name and email; extra columns are
kept as-is. Rows with a blank email are rejected and reported rather than inserted, and
duplicate emails are skipped, so re-running the script is safe.
"""
from __future__ import annotations

import argparse
import csv
import sqlite3


def import_csv(csv_path: str, db_path: str) -> dict[str, int]:
    inserted = skipped_duplicate = rejected = 0
    with open(csv_path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "email" not in [f.strip().lower() for f in reader.fieldnames]:
            raise ValueError("CSV must have a header row containing at least name and email")
        with sqlite3.connect(db_path) as conn:
            conn.execute(
                "CREATE TABLE IF NOT EXISTS users ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT,"
                "name TEXT NOT NULL,"
                "email TEXT NOT NULL UNIQUE)"
            )
            for row in reader:
                name = (row.get("name") or "").strip()
                email = (row.get("email") or "").strip()
                if not name or not email:
                    rejected += 1
                    continue
                try:
                    conn.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
                    inserted += 1
                except sqlite3.IntegrityError:
                    skipped_duplicate += 1
    return {"inserted": inserted, "duplicates": skipped_duplicate, "rejected": rejected}


def main() -> None:
    parser = argparse.ArgumentParser(description="Import a users CSV into SQLite.")
    parser.add_argument("csv_path")
    parser.add_argument("--db", default="users.db")
    args = parser.parse_args()
    result = import_csv(args.csv_path, args.db)
    print(f"Inserted {result['inserted']}, duplicates {result['duplicates']}, rejected {result['rejected']}")


if __name__ == "__main__":
    main()
