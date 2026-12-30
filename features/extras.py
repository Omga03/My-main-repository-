"""Own courses, role-play partner, built-in video calls, reminders, prices, problem reports."""
import json
from datetime import datetime, timedelta

from flask import abort, g, jsonify, redirect, render_template, request, url_for

import core
import notify
from content import ROLEPLAYS
from features.learn import parse_quiz


def custom_unit(uid):
    """A tutor-made unit ('c12') shaped like the built-in ones, or None."""
    if not (uid.startswith("c") and uid[1:].isdigit()):
        return None
    row = core.one("SELECT * FROM custom_units WHERE id=?", uid[1:])
    if not row:
        return None
    return {"id": uid, "course": row["course"], "title": (row["title"],) * 2, "note": (row["note"],) * 2,
            "quiz": row["quiz"], "task": (row["task"],) * 2, "words": row["words"], "checks": ()}


def custom_units():
    return [custom_unit(f"c{r['id']}") for r in core.rows("SELECT id FROM custom_units ORDER BY course, id")]


def prices():
    row = core.one("SELECT value FROM site_text WHERE key='prices'")
    return row["value"] if row else ""


def send_reminders():
    """Email each student once about lessons in the next 24 hours. Run hourly."""
    if not notify.enabled():
        return 0
    now = core.now_utc()
    due = core.rows("SELECT * FROM lessons WHERE status='planned' AND reminded=0 AND starts_utc>? AND starts_utc<=?",
                    now.isoformat(), (now + timedelta(hours=24)).isoformat())
    sent = 0
    for lesson in due:
        student = core.one("SELECT * FROM users WHERE id=?", lesson["student_id"])
        if not student["email"]:
            continue
        hours = max(1, round((datetime.fromisoformat(lesson["starts_utc"]) - now).total_seconds() / 3600))
        try:
            notify.deliver(student["email"], "English lesson soon / Скоро урок",
                           f"{lesson['topic']}: in about {hours} h / примерно через {hours} ч.")
        except OSError:
            continue
        core.run("UPDATE lessons SET reminded=1 WHERE id=?", lesson["id"])
        sent += 1
    return sent


def register(app):
    app.jinja_env.globals.update(prices=prices, mail_on=notify.enabled)

    @app.cli.command("send-reminders")
    def remind():
        print(f"Reminders sent: {send_reminders()}")

    @app.route("/courses/build", methods=["GET", "POST"])
    @core.login_required("tutor")
    def builder():
        form = {}
        if request.method == "POST":
            form = {k: request.form.get(k, "").strip() for k in ("course", "title", "note", "quiz", "task")}
            words = max(10, min(500, request.form.get("words", 50, type=int)))
            try:
                parse_quiz(form["quiz"])
                if not (form["course"] and form["title"] and form["task"]):
                    raise ValueError(core.tr("fill in every field", "заполните все поля"))
            except ValueError as error:
                core.say(f"Please check: {error}", f"Проверьте: {error}")
            else:
                core.run("INSERT INTO custom_units (course,title,note,quiz,task,words) VALUES (?,?,?,?,?,?)",
                         form["course"], form["title"], form["note"], form["quiz"], form["task"], words)
                core.say("Unit added.", "Тема добавлена.")
                return redirect(url_for("builder"))
        return render_template("builder.html", units=custom_units(), form=form)

    @app.post("/courses/<int:unit_id>/delete")
    @core.login_required("tutor")
    def delete_unit(unit_id):
        core.run("DELETE FROM custom_units WHERE id=?", unit_id)
        core.run("DELETE FROM unit_scores WHERE unit=?", f"c{unit_id}")
        return redirect(url_for("builder"))

    @app.post("/prices")
    @core.login_required("tutor")
    def set_prices():
        core.run("INSERT INTO site_text VALUES ('prices',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                 request.form.get("prices", "").strip()[:2000])
        core.say("Saved.", "Сохранено.")
        return redirect(url_for("settings"))

    @app.get("/practice/roleplay")
    @core.login_required()
    def roleplays():
        return render_template("roleplays.html", scenes=ROLEPLAYS)

    @app.get("/practice/roleplay/<scene>")
    @core.login_required()
    def roleplay(scene):
        data = ROLEPLAYS.get(scene) or abort(404)
        return render_template("roleplay.html", scene=data, lines=json.dumps(data["lines"]))

    @app.post("/drills/<level>/<int:number>/report")
    @core.login_required()
    def report(level, number):
        note = request.form.get("note", "").strip()[:500]
        if note:
            core.run("INSERT INTO flags (user_id,item,note) VALUES (?,?,?)",
                     g.user["id"], f"{level[:2]}/{number}", note)
            core.say("Thank you. Your tutor will see it.", "Спасибо. Преподаватель увидит.")
        return redirect(url_for("take_drill", level=level, number=number))

    @app.post("/flags/<int:flag_id>/delete")
    @core.login_required("tutor")
    def clear_flag(flag_id):
        core.run("DELETE FROM flags WHERE id=?", flag_id)
        return redirect(url_for("home"))

    # Built-in one-to-one video. The server only passes connection messages between the two sides.
    def room(student_id):
        if not core.student_or_none(student_id) or (not core.is_tutor() and student_id != g.user["id"]):
            abort(404)

    @app.get("/video/<int:student_id>")
    @core.login_required()
    def video(student_id):
        room(student_id)
        return render_template("video.html", student_id=student_id)

    @app.route("/video/<int:student_id>/signal", methods=["GET", "POST"])
    @core.login_required()
    def signal(student_id):
        room(student_id)
        old = (core.now_utc() - timedelta(minutes=2)).isoformat()
        core.run("DELETE FROM signals WHERE at<?", old)
        role = "tutor" if core.is_tutor() else "student"
        if request.method == "POST":
            data = request.form.get("data", "")[:20000]
            if request.form.get("fresh") == "1":
                core.run("DELETE FROM signals WHERE student_id=? AND sender=?", student_id, role)
            core.run("INSERT INTO signals (student_id,sender,data,at) VALUES (?,?,?,?)",
                     student_id, role, data, core.now_utc().isoformat())
            return jsonify(ok=True)
        after = request.args.get("after", 0, type=int)
        found = core.rows("SELECT id, data FROM signals WHERE student_id=? AND sender!=? AND id>? ORDER BY id",
                          student_id, role, after)
        return jsonify([dict(r) for r in found])
