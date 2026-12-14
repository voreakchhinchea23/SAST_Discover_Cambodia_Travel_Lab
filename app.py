from contextlib import closing, contextmanager
import os
import sqlite3
from flask import Flask, render_template, request

app = Flask(__name__)
DB = os.environ.get('DATABASE_PATH', 'travel.db')
TOURS = [
    ('Angkor Wat', 'Siem Reap', 'Explore ancient temples and sunrise views.', 79, 'temple'),
    ('Koh Rong', 'Preah Sihanouk', 'Relax on white sand beaches and turquoise waters.', 129, 'island'),
    ('Royal Palace', 'Phnom Penh', 'Discover Khmer architecture and royal heritage.', 39, 'palace'),
    ('Kampot Escape', 'Kampot', 'Explore riverside villages and pepper farms.', 59, 'river'),
    ('Mondulkiri Highlands', 'Mondulkiri', 'Discover forest landscapes and waterfalls.', 149, 'forest'),
    ('Battambang Heritage', 'Battambang', 'Experience countryside and local arts.', 49, 'heritage'),
]


def connect():
    db_path = app.config.get('DATABASE_PATH') or DB
    db = sqlite3.connect(db_path)
    db.row_factory = sqlite3.Row
    return db


@contextmanager
def get_db():
    """Open a SQLite connection with transaction handling and guaranteed close."""
    with closing(connect()) as db:
        with db:
            yield db


def init_db():
    with get_db() as db:
        db.execute(
            'CREATE TABLE IF NOT EXISTS tours '
            '(id INTEGER PRIMARY KEY, name TEXT, province TEXT, '
            'description TEXT, price INTEGER, theme TEXT)'
        )
        if not db.execute('SELECT COUNT(*) FROM tours').fetchone()[0]:
            db.executemany(
                'INSERT INTO tours(name, province, description, price, theme) '
                'VALUES (?, ?, ?, ?, ?)',
                TOURS,
            )


def escape_like(value):
    """Escape SQLite LIKE wildcards so user input matches literally."""
    return value.replace('\\', '\\\\').replace('%', '\\%').replace('_', '\\_')


init_db()


@app.after_request
def add_security_headers(response):
    response.headers.setdefault(
        'Content-Security-Policy',
        "default-src 'self'; style-src 'self'; object-src 'none'; "
        "base-uri 'self'; frame-ancestors 'none'",
    )
    response.headers.setdefault('X-Content-Type-Options', 'nosniff')
    response.headers.setdefault('X-Frame-Options', 'DENY')
    response.headers.setdefault('Referrer-Policy', 'strict-origin-when-cross-origin')
    return response


@app.get('/')
def home():
    with get_db() as db:
        tours = db.execute('SELECT * FROM tours').fetchall()
    return render_template('index.html', tours=tours, query='', message='')


@app.get('/search')
def search():
    query = request.args.get('q', '')
    pattern = f'%{escape_like(query)}%'
    with get_db() as db:
        tours = db.execute(
            "SELECT * FROM tours WHERE name LIKE ? ESCAPE '\\' "
            "OR province LIKE ? ESCAPE '\\'",
            (pattern, pattern),
        ).fetchall()
    return render_template('index.html', tours=tours, query=query, message='Search results')


@app.get('/welcome')
def welcome():
    name = request.args.get('name', '').strip() or 'Traveler'
    return render_template('welcome.html', name=name)


if __name__ == '__main__':
    app.run(
        host=os.environ.get('HOST', '127.0.0.1'),
        port=int(os.environ.get('PORT', '5000')),
    )
