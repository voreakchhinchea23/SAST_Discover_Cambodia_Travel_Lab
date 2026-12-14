import os
import sqlite3
from flask import Flask, render_template, request
app = Flask(__name__)
DB = os.environ.get('DATABASE_PATH', 'travel.db')
TOURS = [('Angkor Wat','Siem Reap','Explore ancient temples and sunrise views.',79,'temple'),('Koh Rong','Preah Sihanouk','Relax on white sand beaches and turquoise waters.',129,'island'),('Royal Palace','Phnom Penh','Discover Khmer architecture and royal heritage.',39,'palace'),('Kampot Escape','Kampot','Explore riverside villages and pepper farms.',59,'river'),('Mondulkiri Highlands','Mondulkiri','Discover forest landscapes and waterfalls.',149,'forest'),('Battambang Heritage','Battambang','Experience countryside and local arts.',49,'heritage')]
def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute('CREATE TABLE IF NOT EXISTS tours (id INTEGER PRIMARY KEY, name TEXT, province TEXT, description TEXT, price INTEGER, theme TEXT)')
        if not db.execute('SELECT COUNT(*) FROM tours').fetchone()[0]:
            db.executemany('INSERT INTO tours(name,province,description,price,theme) VALUES (?,?,?,?,?)', TOURS)
init_db()

@app.get('/')
def home():
    with connect() as db:
        tours = db.execute('SELECT * FROM tours').fetchall()
    return render_template('index.html', tours=tours, query='', message='')

@app.get('/search')
def search():
    query = request.args.get('q', '')
    with connect() as db:
        try:
            tours = db.execute("SELECT * FROM tours WHERE name LIKE '%" + query + "%' OR province LIKE '%" + query + "%'").fetchall()
        except sqlite3.Error:
            tours = []
    return render_template('index.html', tours=tours, query=query, message='Search results')

@app.get('/welcome')
def welcome():
    name = request.args.get('name', 'Traveler')
    return '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/static/style.css"><title>Welcome | Discover Cambodia</title></head><body><main class="wrap welcome"><h1>Welcome, ' + name + '!</h1><p>Your Cambodian adventure awaits.</p><a href="/">Explore destinations</a></main></body></html>'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '5000')))
