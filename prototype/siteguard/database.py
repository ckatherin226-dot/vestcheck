"""SQLite persistence: immutable AI reports and appended review records."""
import json
import sqlite3
from datetime import datetime, timezone
from .config import DB
from .errors import Problem

REVIEW_STATES = ('Concern confirmed', 'Concern not confirmed', 'Unable to assess', 'Further action needed')

def init():
    with sqlite3.connect(DB) as c:
        c.execute('CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, created TEXT, payload TEXT)')
        c.execute('CREATE TABLE IF NOT EXISTS reviews (id INTEGER PRIMARY KEY AUTOINCREMENT, report_id TEXT NOT NULL REFERENCES reports(id), created TEXT NOT NULL, outcome TEXT NOT NULL, notes TEXT NOT NULL)')

def save(r):
    if r.get('mode') != 'ai':
        raise Problem('Only actual inspections can be stored.')
    with sqlite3.connect(DB) as c:
        c.execute('INSERT INTO reports VALUES (?,?,?)', (r['id'], r['created'], json.dumps(r)))

def record_review(report_id, outcome, notes):
    if outcome not in REVIEW_STATES or not isinstance(notes, str) or not notes.strip() or len(notes) > 2000:
        raise Problem('Choose a review outcome and enter 1–2000 characters of notes.')
    with sqlite3.connect(DB) as c:
        c.execute('PRAGMA foreign_keys = ON')
        if not c.execute('SELECT 1 FROM reports WHERE id = ?', (report_id,)).fetchone():
            raise Problem('Saved report not found.', 404)
        c.execute('INSERT INTO reviews(report_id, created, outcome, notes) VALUES (?,?,?,?)',
                  (report_id, datetime.now(timezone.utc).isoformat(), outcome, notes.strip()))

def get_reviews(report_id):
    with sqlite3.connect(DB) as c:
        c.row_factory = sqlite3.Row
        return [dict(row) for row in c.execute('SELECT created, outcome, notes FROM reviews WHERE report_id = ? ORDER BY id', (report_id,))]

def history():
    with sqlite3.connect(DB) as c:
        return [json.loads(x[0]) for x in c.execute('SELECT payload FROM reports ORDER BY created DESC LIMIT 50')]
