"""SQLite persistence for findings only (not photographs)."""
import json
import sqlite3
from .config import DB

def init():
    with sqlite3.connect(DB) as c:
        c.execute('CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, created TEXT, payload TEXT)')

def save(r):
    with sqlite3.connect(DB) as c:
        c.execute('INSERT INTO reports VALUES (?,?,?)', (r['id'], r['created'], json.dumps(r)))

def history():
    with sqlite3.connect(DB) as c:
        return [json.loads(x[0]) for x in c.execute('SELECT payload FROM reports ORDER BY created DESC LIMIT 50')]
