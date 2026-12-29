"""Small tutoring portal: tutor and student logins, homework with PDFs."""
import os
import secrets
import sqlite3
import uuid
from functools import wraps
from pathlib import Path

import click
from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  username TEXT NOT NULL UNIQUE COLLATE NOCASE,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('tutor', 'student'))
);
CREATE TABLE IF NOT EXISTS homework (
  id INTEGER PRIMARY KEY,
  student_id INTEGER NOT NULL REFERENCES users(id),
  title TEXT NOT NULL,
  details TEXT NOT NULL DEFAULT '',
  due TEXT NOT NULL DEFAULT '',
  pdf_stored TEXT,
  pdf_name TEXT,
  done INTEGER NOT NULL DEFAULT 0
);
"""


def create_app(data_dir=None):
    app = Flask(__name__)
    data = Path(data_dir or os.environ.get("DATA_DIR") or app.instance_path)
    uploads = data / "uploads"
    uploads.mkdir(parents=True, exist_ok=True)

    key_file = data / "secret_key"
    if not key_file.exists():
        key_file.write_text(secrets.token_hex(32))
        key_file.chmod(0o600)
    app.config.update(
        SECRET_KEY=key_file.read_text(),
        MAX_CONTENT_LENGTH=10 * 1024 * 1024,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE") == "1",
    )

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(data / "site.db")
            g.db.row_factory = sqlite3.Row
            g.db.execute("PRAGMA foreign_keys = ON")
        return g.db

    @app.teardown_appcontext
    def close_db(_):
        if "db" in g:
            g.pop("db").close()

    with app.app_context():
        db().executescript(SCHEMA)

    def add_user(username, password, role):
        """Return an error message, or None on success."""
        username = username.strip()
        if not username or len(password) < 8:
            return "Need a username and a password of 8+ characters."
        try:
            with db():
                db().execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    (username, generate_password_hash(password), role))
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

    @app.before_request
    def load_user_and_check_csrf():
        g.user = None
        if "user_id" in session:
            g.user = db().execute("SELECT * FROM users WHERE id = ?",
                                  (session["user_id"],)).fetchone()
        if request.method == "POST":
            token = session.get("csrf", "")
            sent = request.form.get("csrf", "")
            if not token or not secrets.compare_digest(token.encode(), sent.encode()):
                abort(400)

    @app.context_processor
    def csrf_helper():
        def csrf_token():
            if "csrf" not in session:
                session["csrf"] = secrets.token_hex(16)
            return session["csrf"]
        return {"csrf_token": csrf_token}

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            user = db().execute("SELECT * FROM users WHERE username = ?",
                                (request.form.get("username", "").strip(),)).fetchone()
            if user and check_password_hash(user["password_hash"],
                                            request.form.get("password", "")):
                session.clear()
                session["user_id"] = user["id"]
                return redirect(url_for("home"))
            flash("Wrong username or password / Неверный логин или пароль")
        return render_template("login.html")

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.get("/")
    @login_required()
    def home():
        query = ("SELECT h.*, u.username FROM homework h "
                 "JOIN users u ON u.id = h.student_id ")
        if g.user["role"] == "tutor":
            students = db().execute(
                "SELECT id, username FROM users WHERE role = 'student' "
                "ORDER BY username").fetchall()
            items = db().execute(query + "ORDER BY h.done, h.id DESC").fetchall()
            return render_template("tutor.html", students=students, items=items)
        items = db().execute(query + "WHERE h.student_id = ? ORDER BY h.done, h.id DESC",
                             (g.user["id"],)).fetchall()
        return render_template("student.html", items=items)

    @app.post("/students")
    @login_required("tutor")
    def new_student():
        error = add_user(request.form.get("username", ""),
                         request.form.get("password", ""), "student")
        flash(error or "Student added.")
        return redirect(url_for("home"))

    @app.post("/homework")
    @login_required("tutor")
    def new_homework():
        title = request.form.get("title", "").strip()
        student = db().execute(
            "SELECT id FROM users WHERE id = ? AND role = 'student'",
            (request.form.get("student_id"),)).fetchone()
        if not title or not student:
            flash("Pick a student and enter a title.")
            return redirect(url_for("home"))
        stored = name = None
        pdf = request.files.get("pdf")
        if pdf and pdf.filename:
            if not pdf.filename.lower().endswith(".pdf") or pdf.stream.read(5) != b"%PDF-":
                flash("That file is not a PDF.")
                return redirect(url_for("home"))
            pdf.stream.seek(0)
            stored, name = f"{uuid.uuid4().hex}.pdf", Path(pdf.filename).name
            pdf.save(uploads / stored)
        with db():
            db().execute(
                "INSERT INTO homework (student_id, title, details, due, pdf_stored, pdf_name) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (student["id"], title, request.form.get("details", "").strip(),
                 request.form.get("due", ""), stored, name))
        flash("Homework assigned.")
        return redirect(url_for("home"))

    def own_homework(homework_id):
        """Fetch homework the current user may see, else 404."""
        row = db().execute("SELECT * FROM homework WHERE id = ?", (homework_id,)).fetchone()
        if not row or (g.user["role"] == "student" and row["student_id"] != g.user["id"]):
            abort(404)
        return row

    @app.get("/homework/<int:homework_id>/pdf")
    @login_required()
    def homework_pdf(homework_id):
        row = own_homework(homework_id)
        if not row["pdf_stored"]:
            abort(404)
        return send_from_directory(uploads, row["pdf_stored"], as_attachment=True,
                                   download_name=row["pdf_name"])

    @app.post("/homework/<int:homework_id>/toggle")
    @login_required()
    def toggle(homework_id):
        own_homework(homework_id)
        with db():
            db().execute("UPDATE homework SET done = 1 - done WHERE id = ?", (homework_id,))
        return redirect(url_for("home"))

    @app.cli.command("create-tutor")
    @click.argument("username")
    @click.password_option()
    def create_tutor(username, password):
        """Create your tutor (admin) account."""
        error = add_user(username, password, "tutor")
        if error:
            raise click.ClickException(error)
        click.echo("Tutor account created.")

    app.add_user = add_user
    return app
