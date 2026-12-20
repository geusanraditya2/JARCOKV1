import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path


class Database:
    def __init__(self, path=None):
        if path is None:
            root = Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'JARCOK'
            root.mkdir(parents=True, exist_ok=True)
            path = root / 'activity.sqlite3'
        self.path = str(path)
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS activity (
                    id INTEGER PRIMARY KEY, kind TEXT NOT NULL, content TEXT NOT NULL,
                    created TEXT NOT NULL DEFAULT (datetime('now','localtime')));
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY, content TEXT NOT NULL,
                    created TEXT NOT NULL DEFAULT (datetime('now','localtime')));
            """)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def log(self, kind, content):
        with self.connect() as db:
            db.execute('INSERT INTO activity(kind,content) VALUES (?,?)', (kind, content))

    def history(self, query='', limit=200):
        with self.connect() as db:
            return db.execute('SELECT * FROM activity WHERE instr(lower(content),lower(?)) > 0 ORDER BY id DESC LIMIT ?', (query, limit)).fetchall()

    def delete_history(self, item=None):
        with self.connect() as db:
            if item is None:
                db.execute('DELETE FROM activity')
            else:
                db.execute('DELETE FROM activity WHERE id=?', (item,))

    def save_note(self, content):
        with self.connect() as db:
            db.execute('INSERT INTO notes(content) VALUES (?)', (content,))

    def notes(self):
        with self.connect() as db:
            return db.execute('SELECT * FROM notes ORDER BY id DESC').fetchall()
