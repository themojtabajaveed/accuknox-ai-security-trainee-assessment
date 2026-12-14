import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import csv_to_sqlite  # noqa: E402


class CsvImportTests(unittest.TestCase):
    def _write(self, tmp, content):
        path = os.path.join(tmp, "users.csv")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(content)
        return path

    def test_imports_valid_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = self._write(tmp, "name,email\nAsha,asha@example.com\nRavi,ravi@example.com\n")
            db = os.path.join(tmp, "users.db")
            result = csv_to_sqlite.import_csv(csv_path, db)
            self.assertEqual(result["inserted"], 2)
            with sqlite3.connect(db) as conn:
                rows = conn.execute("SELECT name, email FROM users ORDER BY id").fetchall()
            self.assertEqual(rows, [("Asha", "asha@example.com"), ("Ravi", "ravi@example.com")])

    def test_skips_duplicates_and_rejects_blank_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = self._write(
                tmp,
                "name,email\nAsha,asha@example.com\nAsha again,asha@example.com\nNoEmail,\n",
            )
            db = os.path.join(tmp, "users.db")
            result = csv_to_sqlite.import_csv(csv_path, db)
            self.assertEqual(result, {"inserted": 1, "duplicates": 1, "rejected": 1})

    def test_missing_email_column_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = self._write(tmp, "name,phone\nAsha,12345\n")
            with self.assertRaises(ValueError):
                csv_to_sqlite.import_csv(csv_path, os.path.join(tmp, "users.db"))


if __name__ == "__main__":
    unittest.main()
