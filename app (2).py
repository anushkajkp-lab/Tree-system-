from flask import Flask, request, redirect, url_for, render_template_string, send_from_directory, abort
from werkzeug.utils import secure_filename
from pathlib import Path
import sqlite3
import uuid
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "tree_records.db"
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

HTML = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tree Registration Prototype</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f6f1;color:#203126;font-family:Arial,sans-serif}
header{background:#205b3b;color:white;padding:22px 16px}header h1{margin:0 0 6px;font-size:24px}
header p{margin:0;color:#e1eee4}main{max-width:780px;margin:18px auto;padding:0 14px 36px}
.card{background:white;border-radius:14px;padding:18px;margin-bottom:16px;box-shadow:0 2px 10px #17351b12}
h2{font-size:19px;margin:0 0 12px}label{display:block;font-weight:600;margin:13px 0 6px}
input,select,textarea{width:100%;padding:12px;border:1px solid #bdcbbf;border-radius:8px;font:inherit;background:white}
textarea{min-height:70px}button{width:100%;padding:13px;margin-top:16px;border:0;border-radius:9px;background:#205b3b;color:white;font-size:16px;font-weight:bold}
.notice{padding:12px;border-radius:9px;margin-bottom:14px;background:#e6f6e9;border:1px solid #9acda4}
.error{background:#fff0ed;border-color:#e5aaa0}.record{border-top:1px solid #e5ebe6;padding:13px 0}
.record:first-of-type{border-top:0}.id{font-family:monospace;color:#205b3b;font-weight:bold;overflow-wrap:anywhere}
.muted{font-size:13px;color:#66756a}.tag{display:inline-block;background:#fff2d8;color:#76500b;padding:3px 8px;border-radius:20px;font-size:12px}
a{color:#205b3b}.preview{max-width:100%;max-height:220px;border-radius:9px;margin-top:8px}
@media(min-width:650px){.grid{display:grid;grid-template-columns:1fr 1fr;gap:0 14px}}
</style></head><body>
<header><h1>Tree Registration</h1><p>Register, save and reopen individual tree records.</p></header>
<main>
{% if message %}<div class="notice">{{ message }}</div>{% endif %}
{% if error %}<div class="notice error">{{ error }}</div>{% endif %}
<section class="card">
<h2>Register a tree</h2>
<form method="post" action="{{ url_for('register') }}" enctype="multipart/form-data">
<div class="grid">
<div><label for="species">Tree species *</label><input id="species" name="species" required maxlength="100" placeholder="Example: Neem"></div>
<div><label for="location">Location / planting site *</label><input id="location" name="location" required maxlength="160" placeholder="Example: Demonstration Plot A"></div>
</div>
<label for="health">Initial health observation *</label>
<select id="health" name="health" required>
<option value="">Choose status</option><option>Healthy</option><option>Needs observation</option><option>Unhealthy</option><option>Unknown</option>
</select>
<label for="tree_id">Manual tree ID (optional)</label>
<input id="tree_id" name="tree_id" maxlength="50" placeholder="Leave blank to generate a unique ID">
<p class="muted">If you enter an ID already in use, the record will be rejected.</p>
<label for="photo">Tree photograph (optional)</label><input id="photo" name="photo" type="file" accept=".jpg,.jpeg,.png,.webp">
<label for="substitute">Photo substitute / simulated image description</label>
<textarea id="substitute" name="substitute" placeholder="If no photo is available, describe the clearly labelled simulated substitute. Example: SIMULATED: sample neem tree image not from field visit."></textarea>
<label for="notes">Additional notes (optional)</label><textarea id="notes" name="notes" placeholder="Observation notes"></textarea>
<button type="submit">Save tree record</button>
</form>
<p class="muted">A record must include either a photograph or a clearly labelled simulated photo substitute.</p>
</section>
<section class="card"><h2>Saved records ({{ records|length }})</h2>
{% for r in records %}
<div class="record"><div class="id">{{ r['tree_id'] }}</div>
<strong>{{ r['species'] }}</strong> — {{ r['location'] }}<br>
<span class="muted">Health: {{ r['health'] }} · {{ r['created_at'] }}</span>
{% if r['simulated'] %} <span class="tag">SIMULATED SAMPLE</span>{% endif %}
<br><a href="{{ url_for('record_detail', tree_id=r['tree_id']) }}">Open saved record</a></div>
{% else %}<p class="muted">No records saved yet.</p>{% endfor %}
</section></main></body></html>
"""

DETAIL = """
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tree record</title><style>body{font-family:Arial;background:#f2f6f1;color:#203126;padding:16px}
main{max-width:650px;margin:auto;background:white;border-radius:14px;padding:20px}.id{font-family:monospace;color:#205b3b;font-weight:bold;overflow-wrap:anywhere}
img{max-width:100%;max-height:320px;border-radius:10px}a{color:#205b3b}</style></head><body><main>
<h2>Tree record</h2><p class="id">{{ r['tree_id'] }}</p>
<p><b>Species:</b> {{ r['species'] }}</p><p><b>Location:</b> {{ r['location'] }}</p>
<p><b>Initial health:</b> {{ r['health'] }}</p><p><b>Notes:</b> {{ r['notes'] or 'None' }}</p>
{% if r['photo_filename'] %}<p><b>Associated photograph:</b></p><img src="{{ url_for('uploaded_photo', filename=r['photo_filename']) }}" alt="Tree photograph">
{% else %}<p><b>Photo substitute:</b> {{ r['photo_substitute'] }} <span class="id">(SIMULATED)</span></p>{% endif %}
<p><b>Created:</b> {{ r['created_at'] }}</p>{% if r['simulated'] %}<p><b>Record status:</b> SIMULATED SAMPLE</p>{% endif %}
<p><a href="{{ url_for('home') }}">← Back to all records</a></p></main></body></html>
"""

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS trees(
            tree_id TEXT PRIMARY KEY, species TEXT NOT NULL, location TEXT NOT NULL,
            health TEXT NOT NULL, notes TEXT, photo_filename TEXT,
            photo_substitute TEXT, created_at TEXT NOT NULL, simulated INTEGER NOT NULL DEFAULT 0
        )""")
        # Add the two sample records once, and label them clearly as simulated.
        if con.execute("SELECT COUNT(*) FROM trees").fetchone()[0] == 0:
            samples = [
                ("SIM-TREE-001", "Neem", "Demonstration Plot A", "Healthy",
                 "Sample data for prototype testing.", "SIMULATED: sample neem tree image; not field evidence."),
                ("SIM-TREE-002", "Banyan", "Demonstration Plot B", "Needs observation",
                 "Sample data for prototype testing.", "SIMULATED: sample banyan tree image; not field evidence.")
            ]
            for tid, species, location, health, notes, substitute in samples:
                con.execute("""INSERT INTO trees(tree_id,species,location,health,notes,photo_substitute,created_at,simulated)
                               VALUES(?,?,?,?,?,?,?,1)""",
                            (tid, species, location, health, notes, substitute, datetime.now().strftime("%Y-%m-%d %H:%M")))

def allowed(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def home():
    init_db()
    with db() as con:
        records = con.execute("SELECT * FROM trees ORDER BY created_at DESC, tree_id").fetchall()
    return render_template_string(HTML, records=records,
        message=request.args.get("message"), error=request.args.get("error"))

@app.route("/register", methods=["POST"])
def register():
    species = request.form.get("species", "").strip()
    location = request.form.get("location", "").strip()
    health = request.form.get("health", "").strip()
    manual_id = request.form.get("tree_id", "").strip()
    substitute = request.form.get("substitute", "").strip()
    notes = request.form.get("notes", "").strip()
    photo = request.files.get("photo")

    if not species or not location or health not in {"Healthy", "Needs observation", "Unhealthy", "Unknown"}:
        return redirect(url_for("home", error="Missing or invalid required fields. Enter species, location and health."))
    if not photo or not photo.filename:
        if not substitute or "simulated" not in substitute.lower():
            return redirect(url_for("home", error="Add a photo or a clearly labelled simulated substitute containing the word SIMULATED."))
    filename = None
    if photo and photo.filename:
        if not allowed(photo.filename):
            return redirect(url_for("home", error="Photo must be JPG, JPEG, PNG or WEBP."))
        filename = f"{uuid.uuid4().hex}_{secure_filename(photo.filename)}"
        photo.save(UPLOAD_DIR / filename)

    tree_id = manual_id or ("TREE-" + datetime.now().strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:6].upper())
    try:
        with db() as con:
            con.execute("""INSERT INTO trees(tree_id,species,location,health,notes,photo_filename,photo_substitute,created_at,simulated)
                           VALUES(?,?,?,?,?,?,?,?,0)""",
                        (tree_id, species, location, health, notes, filename, substitute if not filename else None,
                         datetime.now().strftime("%Y-%m-%d %H:%M")))
    except sqlite3.IntegrityError:
        if filename:
            (UPLOAD_DIR / filename).unlink(missing_ok=True)
        return redirect(url_for("home", error=f"Duplicate ID rejected: {tree_id}. Use a different ID."))
    return redirect(url_for("home", message=f"Record saved successfully. New tree ID: {tree_id}"))

@app.route("/tree/<tree_id>")
def record_detail(tree_id):
    with db() as con:
        record = con.execute("SELECT * FROM trees WHERE tree_id=?", (tree_id,)).fetchone()
    if record is None:
        abort(404, "Tree record not found.")
    return render_template_string(DETAIL, r=record)

@app.route("/uploads/<filename>")
def uploaded_photo(filename):
    return send_from_directory(UPLOAD_DIR, filename)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=False)
