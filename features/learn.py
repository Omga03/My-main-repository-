"""Quizzes, flashcards and the lesson library."""
import re
from datetime import timedelta

from flask import abort, g, redirect, render_template, request, url_for

import core

GAPS = {1: 0, 2: 1, 3: 3, 4: 7, 5: 14}  # days until a card in each box returns


def parse_quiz(source):
    """Blocks split by blank lines: question, then '* right', '- wrong' or '= typed answer'."""
    questions = []
    for block in source.replace("\r", "").split("\n\n"):
        lines = [x.strip() for x in block.split("\n") if x.strip() and not x.strip().startswith("```")]
        if not lines:
            continue
        lines[0] = re.sub(r"^\d+[.)]\s+", "", lines[0])
        if lines[0].startswith(">") and len(lines) == 1 and lines[0][1:].strip():
            sentence = lines[0][1:].strip()
            questions.append({"q": "", "options": [], "right": [sentence], "listen": sentence})
            continue
        options = [x[1:].strip() for x in lines[1:] if x[0] in "*-"]
        right = [x[1:].strip() for x in lines[1:] if x[0] == "*"]
        typed = [x[1:].strip() for x in lines[1:] if x[0] == "="]
        if lines[0].startswith("~") and len(lines) == 1:
            sentence = lines[0][1:].strip()
            questions.append({"q": "", "options": [], "right": [sentence],
                              "chips": sorted(sentence.split(), key=str.lower)})
            continue
        if typed and not options:
            questions.append({"q": lines[0], "options": [], "right": typed})
        elif len(right) == 1 and len(options) > 1:
            questions.append({"q": lines[0], "options": sorted(options), "right": right})
        else:
            raise ValueError(lines[0])
    if not questions:
        raise ValueError("empty")
    return questions


def norm(text):
    text = re.sub('[,;:"“”]', " ", text.lower().replace("’", "'"))
    return " ".join(text.strip(" .!?").split())


def audience():
    """Form value '' means all students."""
    value = request.form.get("student_id", "")
    if not value:
        return None
    student = core.student_or_none(value)
    if not student:
        abort(400)
    return student["id"]


def mine(table, order="id DESC"):
    if core.is_tutor():
        return core.rows(f"SELECT * FROM {table} ORDER BY {order}")
    return core.rows(f"SELECT * FROM {table} WHERE student_id IS NULL OR student_id=? ORDER BY {order}",
                     g.user["id"])


def register(app):
    @app.route("/quizzes", methods=["GET", "POST"])
    @core.login_required()
    def quizzes():
        draft, preview = {}, None
        if request.method == "POST":
            if not core.is_tutor():
                abort(403)
            draft = request.form
            title, source = draft.get("title", "").strip(), draft.get("source", "")
            upload = request.files.get("file")
            if upload and upload.filename:
                source = upload.read(100_000).decode("utf-8-sig", errors="replace")
                title = title or upload.filename.rsplit(".", 1)[0]
                draft = {"title": title, "source": source}
            try:
                questions = parse_quiz(source)
                if not title:
                    raise ValueError("title")
            except ValueError as error:
                core.say(f"Check this question: {error}", f"Проверьте вопрос: {error}")
            else:
                if request.form.get("action") == "preview":
                    preview, draft = questions, {"title": title, "source": source}
                    return render_template("quizzes.html", items=mine("quizzes"), attempts=[],
                                           students=core.students(), draft=draft, preview=preview)
                core.run("INSERT INTO quizzes (student_id,title,source) VALUES (?,?,?)",
                         audience(), title, source)
                core.say("Quiz published.", "Тест опубликован.")
                return redirect(url_for("quizzes"))
        attempts = core.rows("SELECT a.*, u.username, q.title FROM attempts a JOIN users u ON u.id=a.user_id "
                             "JOIN quizzes q ON q.id=a.quiz_id WHERE ? OR a.user_id=? ORDER BY a.id DESC LIMIT 20",
                             core.is_tutor(), g.user["id"])
        return render_template("quizzes.html", items=mine("quizzes"), attempts=attempts,
                               students=core.students(), draft=draft, preview=preview)

    @app.route("/quizzes/<int:item_id>", methods=["GET", "POST"])
    @core.login_required()
    def take_quiz(item_id):
        quiz = core.visible("quizzes", item_id)
        questions = parse_quiz(quiz["source"])
        results = None
        if request.method == "POST":
            results = []
            for i, question in enumerate(questions):
                given = request.form.get(f"q{i}", "")
                results.append((given, norm(given) in map(norm, question["right"])))
            score = sum(ok for _, ok in results)
            from features.practice import record  # here to avoid a circular import
            record(questions, results)
            if not core.is_tutor():
                core.run("INSERT INTO attempts (quiz_id,user_id,score,total,day) VALUES (?,?,?,?,?)",
                         item_id, g.user["id"], score, len(questions), core.today().isoformat())
                core.award(g.user["id"], f"quiz:{item_id}:{core.today()}", 5 + score * 2)
        return render_template("quiz.html", quiz=quiz, questions=questions, results=results)

    @app.post("/quizzes/<int:item_id>/delete")
    @core.login_required("tutor")
    def delete_quiz(item_id):
        core.run("DELETE FROM quizzes WHERE id=?", item_id)
        return redirect(url_for("quizzes"))

    @app.route("/words", methods=["GET", "POST"])
    @core.login_required()
    def words():
        if request.method == "POST":
            targets = [g.user["id"]]
            if core.is_tutor():
                chosen = audience()
                targets = [chosen] if chosen else [s["id"] for s in core.students()]
            added = 0
            for line in request.form.get("list", "").splitlines():
                parts = [p.strip() for p in line.split("|")] + [""]
                if len(parts) >= 3 and parts[0] and parts[1]:
                    for student_id in targets:
                        core.run("INSERT INTO words (student_id,english,russian,example,due) VALUES (?,?,?,?,?)",
                                 student_id, parts[0], parts[1], parts[2], core.today().isoformat())
                    added += 1
            core.say(f"Words added: {added}", f"Добавлено слов: {added}")
            return redirect(url_for("words"))
        items = core.rows("SELECT w.*, u.username FROM words w JOIN users u ON u.id=w.student_id "
                          "WHERE ? OR w.student_id=? ORDER BY w.id DESC", core.is_tutor(), g.user["id"])
        due = [] if core.is_tutor() else [w for w in items if w["due"] <= core.today().isoformat()]
        return render_template("words.html", items=items, due=due, students=core.students())

    @app.post("/words/<int:item_id>/review")
    @core.login_required("student")
    def review_word(item_id):
        word = core.visible("words", item_id)
        if word["due"] <= core.today().isoformat():
            box = min(word["box"] + 1, 5) if request.form.get("knew") == "1" else 1
            due = core.today() + timedelta(days=GAPS[box])
            core.run("UPDATE words SET box=?, due=? WHERE id=?", box, due.isoformat(), item_id)
            core.award(g.user["id"], f"word:{item_id}:{core.today()}", 2)
        return redirect(url_for("words") + "#practice")

    @app.post("/words/<int:item_id>/delete")
    @core.login_required()
    def delete_word(item_id):
        core.visible("words", item_id)
        core.run("DELETE FROM words WHERE id=?", item_id)
        return redirect(url_for("words"))

    @app.route("/library", methods=["GET", "POST"])
    @core.login_required()
    def library():
        if request.method == "POST":
            if not core.is_tutor():
                abort(403)
            course = request.form.get("course", "").strip() or "General"
            title = request.form.get("title", "").strip()
            try:
                stored, name = core.save_upload(request.files.get("file"),
                                                core.PDF | core.IMAGE | core.AUDIO | core.VIDEO)
            except ValueError:
                core.say("That file type is not supported.", "Этот тип файла не поддерживается.")
                return redirect(url_for("library"))
            if title:
                core.run("INSERT INTO materials (student_id,course,title,body,link,stored,name) "
                         "VALUES (?,?,?,?,?,?,?)", audience(), course, title,
                         request.form.get("body", "").strip(),
                         core.safe_link(request.form.get("link", "")), stored, name)
                core.say("Added to the library.", "Добавлено в библиотеку.")
            return redirect(url_for("library"))
        courses = {}
        for item in mine("materials", "course, id"):
            courses.setdefault(item["course"], []).append(item)
        return render_template("library.html", courses=courses, students=core.students(),
                               IMAGE=core.IMAGE, AUDIO=core.AUDIO, VIDEO={".mov", ".mp4"})

    @app.get("/library/<int:item_id>/file")
    @core.login_required()
    def material_file(item_id):
        item = core.visible("materials", item_id)
        return core.send_upload(item["stored"], item["name"])

    @app.post("/library/<int:item_id>/delete")
    @core.login_required("tutor")
    def delete_material(item_id):
        item = core.visible("materials", item_id)
        core.run("DELETE FROM materials WHERE id=?", item_id)
        core.remove_uploads(item["stored"])
        return redirect(url_for("library"))
