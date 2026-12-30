"""Dashboard, students, lesson calendar and messages."""
from datetime import datetime, timedelta

from flask import Response, abort, g, redirect, render_template, request, url_for
from werkzeug.security import generate_password_hash

import core
import notify
from content import COURSES

LESSONS = "SELECT l.*, u.username FROM lessons l JOIN users u ON u.id=l.student_id "
PHRASES = [("Could you say that again, please?", "Повторите, пожалуйста."),
           ("What does this word mean?", "Что означает это слово?"),
           ("I've been learning English for a year.", "Я учу английский уже год."),
           ("That sounds like a great idea.", "Отличная идея."),
           ("I'm looking forward to the weekend.", "Жду не дождусь выходных."),
           ("Would you mind speaking more slowly?", "Не могли бы вы говорить медленнее?"),
           ("It depends on the weather.", "Это зависит от погоды.")]


def my_lessons(where="1", *args, limit=100):
    return core.rows(LESSONS + f"WHERE (? OR l.student_id=?) AND {where} ORDER BY l.starts_utc LIMIT {limit}",
                     core.is_tutor(), g.user["id"], *args)


def register(app):
    @app.get("/")
    def home():
        if not g.user:
            return render_template("landing.html", courses=COURSES)
        recent = (core.now_utc() - timedelta(hours=2)).isoformat()
        upcoming = my_lessons("l.status='planned' AND l.starts_utc>?", recent, limit=3)
        todo = core.rows("SELECT h.*, u.username FROM homework h JOIN users u ON u.id=h.student_id "
                         "WHERE (? AND h.done=1 AND h.grade='' AND h.feedback='') "
                         "OR (h.student_id=? AND h.done=0) ORDER BY h.id DESC LIMIT 5",
                         core.is_tutor(), g.user["id"])
        context = {"upcoming": upcoming, "todo": todo, "phrase": PHRASES[core.today().toordinal() % len(PHRASES)]}
        if core.is_tutor():
            context["students"] = [(s, core.progress(s["id"])) for s in core.students()]
            context["flags"] = core.rows("SELECT f.*, u.username FROM flags f JOIN users u ON u.id=f.user_id ORDER BY f.id")
            context["trouble"] = core.rows("SELECT m.key, u.username, m.misses FROM mistakes m "
                                           "JOIN users u ON u.id=m.user_id ORDER BY m.misses DESC, m.id DESC LIMIT 8")
        else:
            context["me"] = core.progress(g.user["id"])
            context["due_words"] = core.one("SELECT COUNT(*) n FROM words WHERE student_id=? AND due<=?",
                                            g.user["id"], core.today().isoformat())["n"]
        return render_template("home.html", zones=core.ZONES, **context)

    @app.post("/students")
    @core.login_required("tutor")
    def new_student():
        error = core.add_user(request.form.get("username", ""), request.form.get("password", ""),
                              "student", request.form.get("tz", "Europe/Moscow"))
        if error:
            core.say(error, "Не удалось: логин занят или пароль короче 8 символов.")
        else:
            core.say("Student added.", "Ученик добавлен.")
        return redirect(url_for("home"))

    @app.post("/students/<int:student_id>/password")
    @core.login_required("tutor")
    def reset_password(student_id):
        password = request.form.get("password", "")
        if not core.student_or_none(student_id):
            abort(404)
        if len(password) >= 8:
            core.run("UPDATE users SET password_hash=? WHERE id=?",
                     generate_password_hash(password), student_id)
            core.say("Password reset.", "Пароль сброшен.")
        else:
            core.say("Use 8+ characters.", "Минимум 8 символов.")
        return redirect(url_for("home"))

    @app.route("/lessons", methods=["GET", "POST"])
    @core.login_required()
    def lessons():
        if request.method == "POST":
            if not core.is_tutor():
                abort(403)
            student = core.student_or_none(request.form.get("student_id"))
            topic = request.form.get("topic", "").strip()
            try:
                first = datetime.fromisoformat(request.form.get("starts", ""))
                minutes = max(10, min(240, int(request.form.get("minutes", 60))))
                weeks = max(1, min(26, int(request.form.get("weeks", 1))))
            except ValueError:
                student = None
            if not student or not topic:
                core.say("Pick a student, topic and time.", "Выберите ученика, тему и время.")
            else:
                for week in range(weeks):
                    # Add weeks in local time so the clock time survives daylight saving.
                    starts = core.to_utc((first + timedelta(weeks=week)).isoformat())
                    core.run("INSERT INTO lessons (student_id,starts_utc,minutes,topic,link) VALUES (?,?,?,?,?)",
                             student["id"], starts.isoformat(), minutes, topic,
                             core.safe_link(request.form.get("link", "")))
                core.say("Lesson scheduled.", "Урок запланирован.")
            return redirect(url_for("lessons"))
        items = my_lessons(limit=200)
        return render_template("lessons.html", students=core.students(),
                               planned=[x for x in items if x["status"] == "planned"],
                               past=[x for x in items if x["status"] != "planned"][::-1])

    @app.post("/lessons/<int:item_id>/update")
    @core.login_required("tutor")
    def update_lesson(item_id):
        row = core.visible("lessons", item_id)
        status = request.form.get("status")
        if status not in ("planned", "done", "cancelled"):
            abort(400)
        core.run("UPDATE lessons SET status=?, notes=? WHERE id=?",
                 status, request.form.get("notes", "").strip(), item_id)
        if status == "done":
            core.award(row["student_id"], f"lesson:{item_id}", 30)
        return redirect(url_for("lessons"))

    @app.get("/lessons/<int:item_id>/calendar.ics")
    @core.login_required()
    def lesson_ics(item_id):
        row = core.visible("lessons", item_id)
        start = datetime.fromisoformat(row["starts_utc"])
        stamp = "%Y%m%dT%H%M%SZ"
        topic = row["topic"].replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;")
        body = "\r\n".join([
            "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//english-lessons//EN", "BEGIN:VEVENT",
            f"UID:lesson-{item_id}@english-lessons", f"DTSTAMP:{core.now_utc():{stamp}}",
            f"DTSTART:{start:{stamp}}", f"DTEND:{start + timedelta(minutes=row['minutes']):{stamp}}",
            f"SUMMARY:English: {topic}", "BEGIN:VALARM", "TRIGGER:-PT30M", "ACTION:DISPLAY",
            "DESCRIPTION:Lesson soon", "END:VALARM", "END:VEVENT", "END:VCALENDAR", ""])
        return Response(body, mimetype="text/calendar",
                        headers={"Content-Disposition": "attachment; filename=lesson.ics"})

    @app.route("/messages", methods=["GET", "POST"])
    @core.login_required()
    def messages():
        if core.is_tutor():
            chosen = core.student_or_none(request.values.get("student", ""))
            student_id = chosen["id"] if chosen else None
        else:
            student_id = g.user["id"]
        target = url_for("messages", student=student_id) if core.is_tutor() else url_for("messages")
        if request.method == "POST":
            if not student_id:
                abort(400)
            body = request.form.get("body", "").strip()[:4000]
            try:
                audio, _ = core.save_upload(request.files.get("audio"), core.AUDIO)
            except ValueError:
                core.say("That recording format is not supported.", "Формат записи не поддерживается.")
                return redirect(target)
            if body or audio:
                other = (core.one("SELECT * FROM users WHERE id=?", student_id) if core.is_tutor()
                         else core.one("SELECT * FROM users WHERE role='tutor'"))
                notify.send(other, "New message / Новое сообщение", f"From / От: {g.user['username']}")
                core.run("INSERT INTO messages (student_id,sender_id,body,audio,sent_utc) VALUES (?,?,?,?,?)",
                         student_id, g.user["id"], body, audio, core.now_utc().isoformat())
                if audio and not core.is_tutor():
                    core.award(g.user["id"], f"speak:{core.today()}", 10)
            return redirect(target)
        thread = []
        if student_id:
            core.run("UPDATE messages SET seen=1 WHERE student_id=? AND sender_id!=?", student_id, g.user["id"])
            thread = core.rows("SELECT * FROM messages WHERE student_id=? ORDER BY id", student_id)
        return render_template("messages.html", thread=thread, student_id=student_id, students=core.students())

    @app.get("/messages/<int:item_id>/audio")
    @core.login_required()
    def message_audio(item_id):
        return core.send_upload(core.visible("messages", item_id)["audio"])
