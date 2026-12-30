"""Selectable courses, unit exercises, writing tasks and the book finder."""
import re

from flask import abort, g, redirect, render_template, request, url_for

import core
from content import COURSES, UNITS
from features.extras import custom_unit, custom_units
from features.learn import norm, parse_quiz
from features.practice import record


def check_writing(unit, subject, body):
    """Simple mechanical checks. They do not judge grammar."""
    words = len(re.findall(r"[A-Za-z']+", body))
    lines = [x.strip().lower() for x in body.splitlines() if x.strip()]
    results = [(core.tr(f"At least {unit['words']} words ({words})", f"Минимум {unit['words']} слов ({words})"),
                words >= unit["words"]),
               (core.tr("Starts with a capital, ends with punctuation", "Заглавная в начале, знак в конце"),
                body[:1].isupper() and (body.rstrip()[-1:] in ".!?" or "signoff" in unit["checks"]))]
    if "subject" in unit["checks"]:
        results.append((core.tr("Has a subject line", "Есть тема письма"), bool(subject)))
    if "greeting" in unit["checks"]:
        results.append((core.tr("Has a greeting", "Есть приветствие"),
                        bool(lines) and lines[0].startswith(("dear", "hi", "hello", "good "))))
    if "signoff" in unit["checks"]:
        ending = " ".join(lines[-3:])
        results.append((core.tr("Has a sign-off", "Есть подпись"),
                        any(x in ending for x in ("regards", "sincerely", "thank", "best", "cheers"))))
    return words, results


def grade(questions):
    results = []
    for i, question in enumerate(questions):
        given = request.form.get(f"q{i}", "")
        results.append((given, norm(given) in map(norm, question["right"])))
    return results


def register(app):
    @app.get("/learn")
    @core.login_required()
    def learn_home():
        track = request.args.get("track") or g.user["track"]
        if track not in COURSES:
            track = "basics"
        best = {r["unit"]: (r["best"], r["total"]) for r in
                core.rows("SELECT * FROM unit_scores WHERE user_id=?", g.user["id"])}
        written = {r["unit"] for r in core.rows("SELECT unit FROM writings WHERE user_id=?", g.user["id"])}
        work = core.rows("SELECT w.*, u.username FROM writings w JOIN users u ON u.id=w.user_id "
                         "WHERE ? OR w.user_id=? ORDER BY w.id DESC LIMIT 30", core.is_tutor(), g.user["id"])
        own = custom_units()
        return render_template("learn.html", courses=COURSES, track=track, best=best,
                               written=written, work=work, own=own,
                               units={**UNITS, **{u["id"]: u for u in own}})

    @app.post("/learn/track")
    @core.login_required()
    def set_track():
        track = request.form.get("track")
        if track not in COURSES:
            abort(400)
        core.run("UPDATE users SET track=? WHERE id=?", track, g.user["id"])
        return redirect(url_for("learn_home"))

    @app.route("/learn/unit/<uid>", methods=["GET", "POST"])
    @core.login_required()
    def unit_page(uid):
        unit = UNITS.get(uid) or custom_unit(uid) or abort(404)
        questions = parse_quiz(unit["quiz"])
        results = None
        if request.method == "POST":
            results = grade(questions)
            record(questions, results)
            score = sum(ok for _, ok in results)
            core.run("INSERT INTO unit_scores VALUES (?,?,?,?) ON CONFLICT(user_id,unit) "
                     "DO UPDATE SET best=MAX(best,excluded.best), total=excluded.total",
                     g.user["id"], uid, score, len(questions))
            if score:
                core.award(g.user["id"], f"unit:{uid}", 5)
        return render_template("unit.html", unit=unit, questions=questions, results=results)

    @app.route("/learn/<track>/test", methods=["GET", "POST"])
    @core.login_required()
    def course_test(track):
        course = COURSES.get(track) or abort(404)
        questions = [q for u in course["units"] for q in parse_quiz(u["quiz"])]
        results = grade(questions) if request.method == "POST" else None
        if results:
            record(questions, results)
        if results and all(ok for _, ok in results):
            core.award(g.user["id"], f"course:{track}", 50)
        title = core.tr(*course["name"])
        return render_template("quiz.html", quiz={"title": title}, questions=questions, results=results)

    @app.route("/learn/unit/<uid>/write", methods=["GET", "POST"])
    @core.login_required()
    def write(uid):
        unit = UNITS.get(uid) or custom_unit(uid) or abort(404)
        subject = request.form.get("subject", "").strip()[:200]
        body = request.form.get("body", "").strip()[:6000]
        checks, words = None, 0
        if request.method == "POST":
            words, checks = check_writing(unit, subject, body)
            if request.form.get("action") == "send" and body and not core.is_tutor():
                core.run("INSERT INTO writings (user_id,unit,subject,body,words,sent_utc) VALUES (?,?,?,?,?,?)",
                         g.user["id"], uid, subject, body, words, core.now_utc().isoformat())
                if words >= unit["words"]:
                    core.award(g.user["id"], f"writing:{uid}", 25)
                core.say("Sent to your tutor.", "Отправлено преподавателю.")
                return redirect(url_for("learn_home"))
        return render_template("write.html", unit=unit, subject=subject, body=body, checks=checks)

    @app.post("/writing/<int:item_id>/review")
    @core.login_required("tutor")
    def review_writing(item_id):
        core.run("UPDATE writings SET grade=?, feedback=? WHERE id=?",
                 request.form.get("grade", "")[:20], request.form.get("feedback", "").strip(), item_id)
        core.say("Feedback saved.", "Отзыв сохранён.")
        return redirect(url_for("learn_home"))

    @app.get("/books")
    @core.login_required()
    def books():
        return render_template("books.html")
