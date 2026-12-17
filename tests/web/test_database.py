import tempfile
import unittest
import sqlite3
from pathlib import Path

from velto_web.database import Database


class DatabaseTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Database(str(Path(self.temp.name) / "test.db"))

        self.db.create_table("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            age INTEGER NOT NULL
        )
        """)

    def tearDown(self):
        self.temp.cleanup()

    def test_insert(self):
        user_id = self.db.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
            ("Velto", "test@example.com", 20)
        )
        self.assertEqual(user_id, 1)

    def test_fetch_one(self):
        self.db.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
            ("Velto", "test@example.com", 20)
        )
        user = self.db.fetch_one(
            "SELECT * FROM users WHERE email = ?",
            ("test@example.com",)
        )
        self.assertEqual(user["name"], "Velto")

    def test_fetch_all(self):
        self.db.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
            ("A", "a@example.com", 20)
        )
        self.db.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
            ("B", "b@example.com", 21)
        )
        self.assertEqual(len(self.db.fetch_all("SELECT * FROM users")), 2)

    def test_update(self):
        user_id = self.db.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
            ("Old", "test@example.com", 20)
        )
        self.db.execute(
            "UPDATE users SET name = ? WHERE id = ?",
            ("New", user_id)
        )
        user = self.db.fetch_one(
            "SELECT * FROM users WHERE id = ?",
            (user_id,)
        )
        self.assertEqual(user["name"], "New")

    def test_delete(self):
        self.db.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
            ("Velto", "test@example.com", 20)
        )
        self.db.execute(
            "DELETE FROM users WHERE email = ?",
            ("test@example.com",)
        )
        self.assertEqual(self.db.fetch_all("SELECT * FROM users"), [])

    def test_duplicate_email(self):
        self.db.execute(
            "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
            ("A", "test@example.com", 20)
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO users (name, email, age) VALUES (?, ?, ?)",
                ("B", "test@example.com", 21)
            )


if __name__ == "__main__":
    unittest.main()
