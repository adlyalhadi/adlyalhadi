from flask import Flask, render_template, request, redirect, url_for, g
import sqlite3

app = Flask(__name__)
DATABASE = 'todo.db'

# Fungsi koneksi database
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

# Tutup koneksi database otomatis saat app context berakhir
@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

# Inisialisasi database dan buat tabel tasks jika belum ada
def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task TEXT NOT NULL,
                category TEXT NOT NULL,
                done INTEGER NOT NULL DEFAULT 0
            )
        ''')
        db.commit()

init_db()

@app.route('/')
def index():
    db = get_db()
    cur = db.execute('SELECT * FROM tasks')
    tasks = cur.fetchall()
    return render_template('index.html', tasks=tasks)

@app.route('/add', methods=['POST'])
def add():
    task_name = request.form.get('task')
    category = request.form.get('category')
    if task_name and category:
        db = get_db()
        db.execute('INSERT INTO tasks (task, category, done) VALUES (?, ?, 0)', (task_name, category))
        db.commit()
    return redirect(url_for('index'))

@app.route('/done/<int:task_id>')
def done(task_id):
    db = get_db()
    db.execute('UPDATE tasks SET done=1 WHERE id=?', (task_id,))
    db.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:task_id>')
def delete(task_id):
    db = get_db()
    db.execute('DELETE FROM tasks WHERE id=?', (task_id,))
    db.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)


