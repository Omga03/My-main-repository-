"""Level drills, access control, video call rooms and live chat updates."""
import hashlib
import hmac

from flask import (
    abort,
    current_app,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)

import core
import notify
from drills import LEVELS, PER_LEVEL, drill, topic
from features.courses import grade
from features.practice import record


def allowed_levels(user):
    """Tutors see all; a student sees what the tutor ticked (nothing ticked yet = all)."""
    if user["role"] == "tutor" or not user["levels"]:
        return list(LEVELS)
    return [x for x in LEVELS if x in user["levels"].split(",")]


def room_url(name):
    """An unguessable Jitsi room per student, plus one shared class room."""
    code = hmac.new(current_app.config["SECRET_KEY"].encode(), f"room:{name}".encode(), hashlib.sha256)
    return f"https://meet.jit.si/SayIt-{code.hexdigest()[:24]}"


def register(app):
    app.jinja_env.globals["room_url"] = room_url

    def check_level(level):
        if level not in LEVELS:
            abort(404)
        if level not in allowed_levels(g.user):
            abort(403)

    @app.get("/drills")
    @core.login_required()
    def drills():
        levels = allowed_levels(g.user)
        level = request.args.get("level")
        level = level if level in levels else levels[0]
        best = {r["unit"]: r["best"] for r in core.rows(
            "SELECT unit, best FROM unit_scores WHERE user_id=? AND unit LIKE ?", g.user["id"], f"drill:{level}:%")}
        numbers = [(n, topic(level, n), best.get(f"drill:{level}:{n}")) for n in range(1, PER_LEVEL + 1)]
        upcoming = next((n for n, _, score in numbers if score is None), None)
        return render_template("drills.html", levels=[(x, LEVELS[x][0]) for x in levels], level=level,
                               numbers=numbers, done=len(best), upcoming=upcoming)

    @app.route("/drills/<level>/<int:number>", methods=["GET", "POST"])
    @core.login_required()
    def take_drill(level, number):
        check_level(level)
        if not 1 <= number <= PER_LEVEL:
            abort(404)
        questions = drill(level, number)
        results = None
        if request.method == "POST":
            results = grade(questions)
            record(questions, results)
            score = sum(ok for _, ok in results)
            key = f"drill:{level}:{number}"
            core.run("INSERT INTO unit_scores VALUES (?,?,?,?) ON CONFLICT(user_id,unit) "
                     "DO UPDATE SET best=MAX(best,excluded.best)", g.user["id"], key, score, len(questions))
            if score and not core.is_tutor():
                core.award(g.user["id"], key, score)
        title = f"{level.upper()} {number}: {core.tr(*topic(level, number))}"
        next_url = url_for("take_drill", level=level, number=number + 1) if number < PER_LEVEL else None
        return render_template("quiz.html", quiz={"title": title}, questions=questions, results=results,
                               next_url=next_url,
                               report_url=url_for("report", level=level, number=number))

    @app.post("/students/<int:student_id>/levels")
    @core.login_required("tutor")
    def set_levels(student_id):
        if not core.student_or_none(student_id):
            abort(404)
        chosen = [x for x in LEVELS if x in request.form.getlist("level")]
        if not chosen:
            core.say("Choose at least one level.", "Выберите хотя бы один уровень.")
        else:
            core.run("UPDATE users SET levels=? WHERE id=?", ",".join(chosen), student_id)
            core.say("Saved.", "Сохранено.")
        return redirect(url_for("home"))

    @app.get("/calls")
    @core.login_required()
    def calls():
        people = core.students() if core.is_tutor() else [g.user]
        return render_template("calls.html", people=people)

    @app.post("/calls/invite/<int:student_id>")
    @core.login_required("tutor")
    def invite(student_id):
        if not core.student_or_none(student_id):
            abort(404)
        core.run("INSERT INTO messages (student_id,sender_id,body,sent_utc) VALUES (?,?,?,?)",
                 student_id, g.user["id"], "[call]", core.now_utc().isoformat())
        notify.send(core.student_or_none(student_id), "Video call / Видеозвонок",
                    "Your tutor invites you to a call. / Преподаватель приглашает на звонок.")
        core.say("Invitation sent in chat.", "Приглашение отправлено в чат.")
        return redirect(url_for("messages", student=student_id))

    @app.get("/messages/latest")
    @core.login_required()
    def latest_message():
        student_id = request.args.get("student", type=int) if core.is_tutor() else g.user["id"]
        row = core.one("SELECT COALESCE(MAX(id),0) n FROM messages WHERE student_id=?", student_id)
        return jsonify(latest=row["n"])
