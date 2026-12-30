"""Shared plumbing: database, auth, uploads, language, time zones."""
import sqlite3
import uuid
from datetime import date, datetime, timedelta, timezone
from functools import wraps
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from flask import abort, current_app, flash, g, redirect, send_from_directory, url_for
from werkzeug.security import generate_password_hash

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE COLLATE NOCASE,
  password_hash TEXT NOT NULL, role TEXT NOT NULL CHECK (role IN ('tutor','student')));
CREATE TABLE IF NOT EXISTS homework (
  id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL REFERENCES users(id),
  title TEXT NOT NULL, details TEXT NOT NULL DEFAULT '', due TEXT NOT NULL DEFAULT '',
  pdf_stored TEXT, pdf_name TEXT, done INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS lessons (
  id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL REFERENCES users(id),
  starts_utc TEXT NOT NULL, minutes INTEGER NOT NULL, topic TEXT NOT NULL,
  link TEXT NOT NULL DEFAULT '', notes TEXT NOT NULL DEFAULT '',
  status TEXT NOT NULL DEFAULT 'planned');
CREATE TABLE IF NOT EXISTS quizzes (
  id INTEGER PRIMARY KEY, student_id INTEGER REFERENCES users(id),
  title TEXT NOT NULL, source TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS attempts (
  id INTEGER PRIMARY KEY, quiz_id INTEGER NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
  user_id INTEGER NOT NULL REFERENCES users(id), score INTEGER NOT NULL,
  total INTEGER NOT NULL, day TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS words (
  id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL REFERENCES users(id),
  english TEXT NOT NULL, russian TEXT NOT NULL, example TEXT NOT NULL DEFAULT '',
  box INTEGER NOT NULL DEFAULT 1, due TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS materials (
  id INTEGER PRIMARY KEY, student_id INTEGER REFERENCES users(id),
  course TEXT NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL DEFAULT '',
  link TEXT NOT NULL DEFAULT '', stored TEXT, name TEXT);
CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY, student_id INTEGER NOT NULL REFERENCES users(id),
  sender_id INTEGER NOT NULL REFERENCES users(id), body TEXT NOT NULL DEFAULT '',
  audio TEXT, sent_utc TEXT NOT NULL, seen INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS activity (
  user_id INTEGER NOT NULL REFERENCES users(id), ref TEXT NOT NULL,
  day TEXT NOT NULL, points INTEGER NOT NULL, UNIQUE (user_id, ref));
CREATE TABLE IF NOT EXISTS writings (
  id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), unit TEXT NOT NULL,
  subject TEXT NOT NULL, body TEXT NOT NULL, words INTEGER NOT NULL, sent_utc TEXT NOT NULL,
  grade TEXT NOT NULL DEFAULT '', feedback TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS unit_scores (
  user_id INTEGER NOT NULL REFERENCES users(id), unit TEXT NOT NULL, best INTEGER NOT NULL,
  total INTEGER NOT NULL, PRIMARY KEY (user_id, unit));
CREATE TABLE IF NOT EXISTS mistakes (
  id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), key TEXT NOT NULL,
  data TEXT NOT NULL, misses INTEGER NOT NULL, fixed INTEGER NOT NULL, UNIQUE (user_id, key));
CREATE TABLE IF NOT EXISTS letters (
  id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), body TEXT NOT NULL,
  written TEXT NOT NULL, opens TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS custom_units (
  id INTEGER PRIMARY KEY AUTOINCREMENT, course TEXT NOT NULL, title TEXT NOT NULL, note TEXT NOT NULL,
  quiz TEXT NOT NULL, task TEXT NOT NULL, words INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS site_text (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS flags (
  id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id), item TEXT NOT NULL, note TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS signals (
  id INTEGER PRIMARY KEY AUTOINCREMENT, student_id INTEGER NOT NULL, sender TEXT NOT NULL,
  data TEXT NOT NULL, at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS failures (who TEXT NOT NULL, at TEXT NOT NULL);
"""

# Columns added after the first version, so existing databases keep their data.
NEW_COLUMNS = {
    "users": {"tz": "TEXT NOT NULL DEFAULT 'Europe/Moscow'",
              "lang": "TEXT NOT NULL DEFAULT 'en'",
              "track": "TEXT NOT NULL DEFAULT 'basics'",
              "levels": "TEXT NOT NULL DEFAULT ''", "email": "TEXT NOT NULL DEFAULT ''"},
    "lessons": {"reminded": "INTEGER NOT NULL DEFAULT 0"},
    "homework": {"answer": "TEXT NOT NULL DEFAULT ''", "answer_stored": "TEXT",
                 "answer_name": "TEXT", "feedback": "TEXT NOT NULL DEFAULT ''",
                 "grade": "TEXT NOT NULL DEFAULT ''"},
}

ZONES = ["Europe/Kaliningrad", "Europe/Moscow", "Europe/Samara", "Asia/Yekaterinburg",
         "Asia/Omsk", "Asia/Novosibirsk", "Asia/Krasnoyarsk", "Asia/Irkutsk",
         "Asia/Yakutsk", "Asia/Vladivostok", "Asia/Kamchatka", "Asia/Bangkok",
         "Asia/Vientiane", "Asia/Almaty", "Europe/Minsk", "Europe/London",
         "America/New_York", "America/Los_Angeles", "UTC"]

PDF, IMAGE = {".pdf"}, {".png", ".jpg", ".jpeg", ".webp"}
AUDIO, VIDEO = {".mp3", ".m4a", ".webm", ".ogg", ".wav", ".mp4"}, {".mp4", ".mov", ".webm"}


def data_dir():
    return Path(current_app.config["DATA_DIR"])


def db():
    if "db" not in g:
        g.db = sqlite3.connect(data_dir() / "site.db")
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def one(sql, *args):
    return db().execute(sql, args).fetchone()


def rows(sql, *args):
    return db().execute(sql, args).fetchall()


def run(sql, *args):
    with db():
        return db().execute(sql, args)


def init_db():
    db().executescript(SCHEMA)
    for table, columns in NEW_COLUMNS.items():
        have = {r["name"] for r in rows(f"PRAGMA table_info({table})")}
        for name, kind in columns.items():
            if name not in have:
                run(f"ALTER TABLE {table} ADD COLUMN {name} {kind}")


def tr(english, russian):
    lang = g.user["lang"] if g.get("user") else g.get("lang", "en")
    return russian if lang == "ru" else english


def say(english, russian):
    flash(tr(english, russian))


def add_user(username, password, role, tz="Europe/Moscow"):
    """Return an error message, or None on success."""
    username = username.strip()
    if not username or len(password) < 8:
        return "Need a username and a password of 8+ characters."
    try:
        run("INSERT INTO users (username, password_hash, role, tz) VALUES (?,?,?,?)",
            username, generate_password_hash(password), role, tz if tz in ZONES else "UTC")
    except sqlite3.IntegrityError:
        return "That username is taken."
    return None


def login_required(role=None):
    def wrap(view):
        @wraps(view)
        def inner(*args, **kwargs):
            if g.user is None:
                return redirect(url_for("login"))
            if role and g.user["role"] != role:
                abort(403)
            return view(*args, **kwargs)
        return inner
    return wrap


def is_tutor():
    return g.user["role"] == "tutor"


def students():
    return rows("SELECT * FROM users WHERE role='student' ORDER BY username")


def student_or_none(value):
    return one("SELECT * FROM users WHERE id=? AND role='student'", value)


def visible(table, item_id):
    """A row the current user may see (NULL student_id means everyone), else 404."""
    row = one(f"SELECT * FROM {table} WHERE id=?", item_id)
    if not row or (not is_tutor() and row["student_id"] not in (None, g.user["id"])):
        abort(404)
    return row


def looks_like(head, ext):
    checks = {".pdf": head.startswith(b"%PDF-"), ".png": head.startswith(b"\x89PNG"),
              ".jpg": head.startswith(b"\xff\xd8"), ".jpeg": head.startswith(b"\xff\xd8"),
              ".webp": head[8:12] == b"WEBP", ".wav": head[8:12] == b"WAVE",
              ".mp3": head.startswith(b"ID3") or head[:1] == b"\xff",
              ".ogg": head.startswith(b"OggS"), ".webm": head.startswith(b"\x1aE\xdf\xa3"),
              ".m4a": head[4:8] == b"ftyp", ".mp4": head[4:8] == b"ftyp",
              ".mov": head[4:8] in (b"ftyp", b"moov", b"wide")}
    return checks.get(ext, False)


def save_upload(file, allowed):
    """Return (stored, original_name); (None, None) if no file; raise ValueError if bad."""
    if not file or not file.filename:
        return None, None
    ext = Path(file.filename).suffix.lower()
    head = file.stream.read(16)
    file.stream.seek(0)
    if ext not in allowed or not looks_like(head, ext):
        raise ValueError(ext)
    stored = uuid.uuid4().hex + ext
    file.save(data_dir() / "uploads" / stored)
    return stored, Path(file.filename).name


def send_upload(stored, name=None):
    if not stored:
        abort(404)
    return send_from_directory(data_dir() / "uploads", stored,
                               as_attachment=stored.endswith(".pdf"),
                               download_name=name or stored)


def remove_uploads(*names):
    for name in names:
        if name:
            (data_dir() / "uploads" / name).unlink(missing_ok=True)


def safe_link(url):
    url = url.strip()
    return url if urlsplit(url).scheme in ("http", "https") else ""


def now_utc():
    return datetime.now(timezone.utc)


def today():
    """The current user's local date."""
    return now_utc().astimezone(ZoneInfo(g.user["tz"])).date()


def to_utc(local_text):
    local = datetime.fromisoformat(local_text).replace(tzinfo=ZoneInfo(g.user["tz"]))
    return local.astimezone(timezone.utc)


def local_time(utc_text):
    when = datetime.fromisoformat(utc_text).astimezone(ZoneInfo(g.user["tz"]))
    return when.strftime("%d.%m.%Y %H:%M")


def award(user_id, ref, points):
    """Give points once per ref, so repeating an action can't farm them."""
    user = one("SELECT tz FROM users WHERE id=?", user_id)
    day = now_utc().astimezone(ZoneInfo(user["tz"])).date().isoformat()
    run("INSERT OR IGNORE INTO activity VALUES (?,?,?,?)", user_id, ref, day, points)


def progress(user_id):
    points = one("SELECT COALESCE(SUM(points),0) AS p FROM activity WHERE user_id=?", user_id)["p"]
    days = {r["day"] for r in rows("SELECT DISTINCT day FROM activity WHERE user_id=?", user_id)}
    tz = ZoneInfo(one("SELECT tz FROM users WHERE id=?", user_id)["tz"])
    cursor = now_utc().astimezone(tz).date()
    if cursor.isoformat() not in days:
        cursor -= timedelta(days=1)
    streak = 0
    while cursor.isoformat() in days:
        streak, cursor = streak + 1, cursor - timedelta(days=1)
    week = [(date.fromordinal(now_utc().astimezone(tz).date().toordinal() - i)) for i in range(6, -1, -1)]
    return {"points": points, "level": points // 100 + 1, "into": points % 100, "streak": streak,
            "week": [(d.strftime("%d"), d.isoformat() in days) for d in week]}
