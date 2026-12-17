import sqlite3
from pathlib import Path


class Database:
    def __init__(self, path="velto.db"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self):
        connection = sqlite3.connect(str(self.path))
        connection.row_factory = sqlite3.Row
        return connection

    def execute(self, query, params=()):
        with self.connect() as connection:
            cursor = connection.execute(query, params)
            return cursor.lastrowid

    def fetch_one(self, query, params=()):
        with self.connect() as connection:
            row = connection.execute(query, params).fetchone()
            return dict(row) if row else None

    def fetch_all(self, query, params=()):
        with self.connect() as connection:
            rows = connection.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    def create_table(self, query):
        self.execute(query)

    def delete_all(self, table):
        if not table.replace("_", "").isalnum():
            raise ValueError("Invalid table name")

        self.execute(f"DELETE FROM {table}")
