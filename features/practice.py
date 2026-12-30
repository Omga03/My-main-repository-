"""Mistake notebook, false friends, listening, sound pairs, letters and progress."""
import json
from datetime import timedelta

from flask import abort, g, redirect, render_template, request, url_for

import core
from content import DICTATION, FALSE_FRIENDS, SOUND_PAIRS
from features.learn import norm

LETTER_DAYS = 90


def record(questions, results):
    """Collect a student's wrong answers; two later right answers clear one."""
    if core.is_tutor():
        return
    for question, (_, ok) in zip(questions, results):
        key = question["q"] or question["right"][0]
        if ok:
            core.run("UPDATE mistakes SET fixed=fixed+1 WHERE user_id=? AND key=?", g.user["id"], key)
        else:
            core.run("INSERT INTO mistakes (user_id,key,data,misses,fixed) VALUES (?,?,?,1,0) "
                     "ON CONFLICT(user_id,key) DO UPDATE SET misses=misses+1, fixed=0, data=excluded.data",
                     g.user["id"], key, json.dumps(question))
    core.run("DELETE FROM mistakes WHERE user_id=? AND fixed>=2", g.user["id"])


def badges(user_id):
    p = core.progress(user_id)

    def count(prefix):
        return core.one("SELECT COUNT(DISTINCT ref) n FROM activity WHERE user_id=? AND ref LIKE ?",
                        user_id, prefix + "%")["n"]

    goals = [(("First step", "Первый шаг"), ("Earn any points", "Получите очки"), p["points"], 1),
             (("Three in a row", "Три дня подряд"), ("3-day streak", "3 дня подряд"), p["streak"], 3),
             (("Writer", "Писатель"), ("Send 3 writing tasks", "Отправьте 3 текста"), count("writing:"), 3),
             (("Speaker", "Оратор"), ("Send voice messages on 5 days", "Голосовые в 5 разных дней"), count("speak:"), 5),
             (("Explorer", "Исследователь"), ("Practise 8 units", "Пройдите 8 тем"), count("unit:"), 8),
             (("Course champion", "Чемпион курса"), ("Ace a course test", "Тест курса без ошибок"), count("course:"), 1)]
    return p, [(name, how, min(have, need), need) for name, how, have, need in goals]


def register(app):
    @app.get("/practice")
    @core.login_required()
    def practice():
        waiting = core.one("SELECT COUNT(*) n FROM mistakes WHERE user_id=?", g.user["id"])["n"]
        return render_template("practice.html", waiting=waiting)

    @app.route("/practice/mistakes", methods=["GET", "POST"])
    @core.login_required("student")
    def mistakes():
        feedback = None
        if request.method == "POST":
            row = core.one("SELECT * FROM mistakes WHERE id=? AND user_id=?",
                           request.form.get("id"), g.user["id"]) or abort(404)
            question = json.loads(row["data"])
            ok = norm(request.form.get("q0", "")) in map(norm, question["right"])
            record([question], [("", ok)])
            if ok:
                core.award(g.user["id"], f"fix:{row['id']}:{core.today()}", 3)
            feedback = (ok, question["right"][0])
        items = core.rows("SELECT * FROM mistakes WHERE user_id=? ORDER BY fixed, id", g.user["id"])
        # Move on to a different question after each answer.
        if feedback and len(items) > 1:
            items = [x for x in items if str(x["id"]) != request.form.get("id")] or items
        current = (items[0]["id"], json.loads(items[0]["data"])) if items else None
        return render_template("mistakes.html", current=current, left=len(items), feedback=feedback)

    @app.route("/practice/false-friends", methods=["GET", "POST"])
    @core.login_required()
    def false_friends():
        results = None
        if request.method == "POST":
            results = [(request.form.get(f"q{i}"), request.form.get(f"q{i}") == item[2])
                       for i, item in enumerate(FALSE_FRIENDS)]
            if not core.is_tutor() and any(ok for _, ok in results):
                core.award(g.user["id"], f"friends:{core.today()}", 8)
        cards = [(item, sorted([item[2], item[3]])) for item in FALSE_FRIENDS]
        return render_template("friends.html", cards=cards, results=results)

    def drill(template, items, name):
        """One item at a time: ?n= picks it, POST checks it."""
        n = request.values.get("n", 0, type=int) % len(items)
        answer, ok = None, None
        if request.method == "POST":
            answer = request.form.get("answer", "")
            right = items[n] if name == "listen" else items[n][int(items[n][2])]
            ok = norm(answer) == norm(right)
            if ok and not core.is_tutor():
                core.award(g.user["id"], f"{name}:{n}:{core.today()}", 3)
        return render_template(template, n=n, item=items[n], total=len(items), answer=answer, ok=ok)

    @app.route("/practice/listening", methods=["GET", "POST"])
    @core.login_required()
    def listening():
        return drill("listening.html", DICTATION, "listen")

    @app.route("/practice/sounds", methods=["GET", "POST"])
    @core.login_required()
    def sounds():
        return drill("sounds.html", SOUND_PAIRS, "sound")

    @app.route("/practice/letter", methods=["GET", "POST"])
    @core.login_required("student")
    def letter():
        if request.method == "POST":
            body = request.form.get("body", "").strip()[:4000]
            if body:
                opens = core.today() + timedelta(days=LETTER_DAYS)
                core.run("INSERT INTO letters (user_id,body,written,opens) VALUES (?,?,?,?)",
                         g.user["id"], body, core.today().isoformat(), opens.isoformat())
                core.say("Sealed. It opens in 90 days.", "Запечатано. Откроется через 90 дней.")
            return redirect(url_for("letter"))
        letters = core.rows("SELECT * FROM letters WHERE user_id=? ORDER BY id DESC", g.user["id"])
        return render_template("letter.html", letters=letters, today=core.today().isoformat())

    @app.get("/progress")
    @core.login_required("student")
    def my_progress():
        p, items = badges(g.user["id"])
        return render_template("progress.html", me=p, badges=items)
