"""English lessons portal for one tutor and their students."""
import os
import re
import secrets
from datetime import timedelta
from pathlib import Path

import click
from flask import Flask, abort, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import core
from features import courses, extras, homework, learn, practice, site, social, studio


def create_app(data_dir=None):
    app = Flask(__name__)
    data = Path(data_dir or os.environ.get("DATA_DIR") or app.instance_path)
    (data / "uploads").mkdir(parents=True, exist_ok=True)
    key_file = data / "secret_key"
    if not key_file.exists():
        key_file.write_text(secrets.token_hex(32))
        key_file.chmod(0o600)
    app.config.update(
        DATA_DIR=str(data), SECRET_KEY=key_file.read_text(),
        MAX_CONTENT_LENGTH=10 * 1024 * 1024, SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE") == "1")

    with app.app_context():
        core.init_db()

    @app.teardown_appcontext
    def close_db(_):
        if "db" in g:
            g.pop("db").close()

    @app.before_request
    def load_user_and_check_csrf():
        g.lang = session.get("lang", "en")
        g.user = None
        if "user_id" in session:
            user = core.one("SELECT * FROM users WHERE id=?", session["user_id"])
            # A password change or reset signs out every other session.
            if user and session.get("stamp") == user["password_hash"][-16:]:
                g.user = user
        if request.method == "POST":
            token, sent = session.get("csrf", ""), request.form.get("csrf", "")
            if not token or not secrets.compare_digest(token.encode(), sent.encode()):
                abort(400)

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; media-src 'self' blob:; img-src 'self' data:; connect-src 'self' https://openlibrary.org https://api.languagetool.org")
        return response

    def csrf_token():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)
        return session["csrf"]

    def unread():
        if not g.user:
            return 0
        if core.is_tutor():
            return core.one("SELECT COUNT(*) n FROM messages WHERE seen=0 AND sender_id=student_id")["n"]
        return core.one("SELECT COUNT(*) n FROM messages WHERE seen=0 AND student_id=? AND sender_id!=?",
                        g.user["id"], g.user["id"])["n"]

    app.jinja_env.globals.update(csrf_token=csrf_token, t=core.tr, unread=unread)
    app.jinja_env.filters["local"] = core.local_time

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            name = request.form.get("username", "").strip()
            who = f"{name.lower()}|{request.remote_addr}"
            since = (core.now_utc() - timedelta(minutes=15)).isoformat()
            core.run("DELETE FROM failures WHERE at<?", since)
            if core.one("SELECT COUNT(*) n FROM failures WHERE who=?", who)["n"] >= 5:
                core.say("Too many tries. Wait 15 minutes.", "Слишком много попыток. Подождите 15 минут.")
                return render_template("login.html"), 429
            user = core.one("SELECT * FROM users WHERE username=?", name)
            if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
                core.run("DELETE FROM failures WHERE who=?", who)
                session.clear()
                session.update(user_id=user["id"], lang=user["lang"],
                               stamp=user["password_hash"][-16:])
                return redirect(url_for("home"))
            core.run("INSERT INTO failures VALUES (?,?)", who, core.now_utc().isoformat())
            core.say("Wrong username or password", "Неверный логин или пароль")
        return render_template("login.html")

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.post("/language")
    def language():
        lang = "ru" if request.form.get("lang") == "ru" else "en"
        session["lang"] = lang
        if g.user:
            core.run("UPDATE users SET lang=? WHERE id=?", lang, g.user["id"])
        return redirect(url_for("home"))

    @app.route("/settings", methods=["GET", "POST"])
    @core.login_required()
    def settings():
        if request.method == "POST":
            tz = request.form.get("tz")
            if tz in core.ZONES:
                core.run("UPDATE users SET tz=? WHERE id=?", tz, g.user["id"])
            if "email" in request.form:
                email = request.form["email"].strip()[:200]
                if email and not re.fullmatch(r"[^@\s,;]+@[^@\s,;]+\.[^@\s,;]+", email):
                    core.say("That email address looks wrong.", "Проверьте адрес почты.")
                    return redirect(url_for("settings"))
                core.run("UPDATE users SET email=? WHERE id=?", email, g.user["id"])
            new = request.form.get("new", "")
            if new:
                if len(new) < 8 or not check_password_hash(g.user["password_hash"],
                                                           request.form.get("old", "")):
                    core.say("Password not changed. Check your current password; use 8+ characters.",
                             "Пароль не изменён. Проверьте текущий пароль; минимум 8 символов.")
                    return redirect(url_for("settings"))
                hashed = generate_password_hash(new)
                core.run("UPDATE users SET password_hash=? WHERE id=?", hashed, g.user["id"])
                session["stamp"] = hashed[-16:]
            core.say("Saved.", "Сохранено.")
            return redirect(url_for("settings"))
        return render_template("settings.html", zones=core.ZONES)

    @app.get("/more")
    @core.login_required()
    def more():
        return render_template("more.html")

    for module in (homework, learn, social, courses, practice, site, studio, extras):
        module.register(app)

    @app.cli.command("create-tutor")
    @click.argument("username")
    @click.option("--tz", default="Asia/Bangkok")
    @click.password_option()
    def create_tutor(username, tz, password):
        """Create your tutor (admin) account."""
        error = core.add_user(username, password, "tutor", tz)
        if error:
            raise click.ClickException(error)
        click.echo("Tutor account created.")

    app.add_user = core.add_user
    return app
