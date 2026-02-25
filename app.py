import os
import sys
import sqlite3
from flask import Flask, g, jsonify, request, render_template
from flaskwebgui import FlaskUI # Uygulama penceresi için

# 📂 Dosya yolları ayarı - GymBuu projesinin EXE içinde çalışmasını sağlar
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, template_folder="templates", static_folder="static")
DB_PATH = os.path.join(BASE_DIR, "data.db")
MY_PORT = 5000

# 🗄️ Veritabanı Fonksiyonları
def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db

def init_db():
    with app.app_context():
        db = get_db()
        db.execute("CREATE TABLE IF NOT EXISTS entries (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, exercise TEXT, sets INTEGER, reps INTEGER, weight REAL)")
        db.execute("CREATE TABLE IF NOT EXISTS body_weights (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, kg REAL)")
        db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY AUTOINCREMENT, date TEXT, content TEXT)")
        db.commit()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

# 🌐 Sayfa ve API Rotaları (Kilo ve Notlar Dahil)
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/entries", methods=["GET", "POST"])
def entries():
    db = get_db()
    if request.method == "GET":
        cur = db.execute("SELECT * FROM entries ORDER BY date DESC")
        return jsonify([dict(r) for r in cur.fetchall()])
    data = request.json
    db.execute("INSERT INTO entries (date, exercise, sets, reps, weight) VALUES (?,?,?,?,?)",
               (data.get("date"), data.get("exercise"), data.get("sets"), data.get("reps"), data.get("weight")))
    db.commit()
    return jsonify({"status": "ok"})

@app.route("/api/weights", methods=["GET", "POST"])
def weights():
    db = get_db()
    if request.method == "GET":
        cur = db.execute("SELECT * FROM body_weights ORDER BY date ASC")
        return jsonify([dict(r) for r in cur.fetchall()])
    data = request.json
    db.execute("INSERT INTO body_weights (date, kg) VALUES (?, ?)", (data.get("date"), data.get("kg")))
    db.commit()
    return jsonify({"status": "ok"})

@app.route("/api/notes", methods=["GET", "POST"])
def notes():
    db = get_db()
    if request.method == "GET":
        cur = db.execute("SELECT * FROM notes ORDER BY id DESC")
        return jsonify([dict(r) for r in cur.fetchall()])
    data = request.json
    db.execute("INSERT INTO notes (date, content) VALUES (?, ?)", (data.get("date"), data.get("content")))
    db.commit()
    return jsonify({"status": "ok"})

# 🗑️ Silme Rotaları
@app.route("/api/entries/<int:entry_id>", methods=["DELETE"])
def delete_entry(entry_id):
    db = get_db()
    db.execute("DELETE FROM entries WHERE id = ?", (entry_id,))
    db.commit()
    return jsonify({"status": "deleted"})

@app.route("/api/weights/<int:w_id>", methods=["DELETE"])
def delete_weight(w_id):
    db = get_db()
    db.execute("DELETE FROM body_weights WHERE id=?", (w_id,))
    db.commit()
    return jsonify({"status": "deleted"})

@app.route("/api/notes/<int:n_id>", methods=["DELETE"])
def delete_note(n_id):
    db = get_db()
    db.execute("DELETE FROM notes WHERE id = ?", (n_id,))
    db.commit()
    return jsonify({"status": "deleted"})

if __name__ == "__main__":
    init_db()
    
    # 🎨 Konsolu temizle ve pembe bilgilendirmeyi yap
    os.system('cls' if os.name == 'nt' else 'clear')
    PINK = '\033[95m'
    RESET = '\033[0m'
    
    print(PINK + "="*50)
    print("           GYMBUU FITNESS TRACKER v1.0")
    print("="*50)
    print("\n[BİLGİ] Pencere açılıyor, terminali kapatmayın.")
    print(f"[PORT] {MY_PORT}")
    print("\n" + "="*50 + RESET)

    # 🚀 Uygulama Penceresini Başlat (Console Based paketleyince pırpır yapmaz)
    # width ve height ayarlarıyla pencere boyutunu belirleyebilirsin
    ui = FlaskUI(app=app, server="flask", port=MY_PORT, width=1200, height=800)
    ui.run()