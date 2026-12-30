from flask import g, redirect, render_template, request, url_for

import core
import notify

LIST = "SELECT h.*, u.username FROM homework h JOIN users u ON u.id=h.student_id "


def register(app):
    def own(item_id):
        return core.visible("homework", item_id)

    def back():
        return redirect(url_for("homework_list"))

    @app.get("/homework")
    @core.login_required()
    def homework_list():
        if core.is_tutor():
            items = core.rows(LIST + "ORDER BY h.done, h.id DESC")
        else:
            items = core.rows(LIST + "WHERE h.student_id=? ORDER BY h.done, h.id DESC", g.user["id"])
        return render_template("homework.html", items=items, students=core.students())

    @app.post("/homework")
    @core.login_required("tutor")
    def new_homework():
        title = request.form.get("title", "").strip()
        student = core.student_or_none(request.form.get("student_id"))
        if not title or not student:
            core.say("Pick a student and enter a title.", "Выберите ученика и введите название.")
            return back()
        try:
            stored, name = core.save_upload(request.files.get("pdf"), core.PDF)
        except ValueError:
            core.say("That file is not a PDF.", "Это не PDF-файл.")
            return back()
        core.run("INSERT INTO homework (student_id,title,details,due,pdf_stored,pdf_name) "
                 "VALUES (?,?,?,?,?,?)", student["id"], title,
                 request.form.get("details", "").strip(), request.form.get("due", ""), stored, name)
        notify.send(student, "New homework / Новое задание", title)
        core.say("Homework assigned.", "Задание отправлено.")
        return back()

    @app.get("/homework/<int:item_id>/pdf")
    @core.login_required()
    def homework_pdf(item_id):
        row = own(item_id)
        return core.send_upload(row["pdf_stored"], row["pdf_name"])

    @app.get("/homework/<int:item_id>/answer")
    @core.login_required()
    def homework_answer(item_id):
        row = own(item_id)
        return core.send_upload(row["answer_stored"], row["answer_name"])

    @app.post("/homework/<int:item_id>/submit")
    @core.login_required("student")
    def submit(item_id):
        row = own(item_id)
        try:
            stored, name = core.save_upload(request.files.get("file"), core.PDF | core.IMAGE | core.AUDIO)
        except ValueError:
            core.say("Use a PDF, photo or audio file.", "Нужен PDF, фото или аудио.")
            return back()
        core.run("UPDATE homework SET answer=?, answer_stored=COALESCE(?,answer_stored), "
                 "answer_name=COALESCE(?,answer_name), done=1 WHERE id=?",
                 request.form.get("answer", "").strip(), stored, name, row["id"])
        core.award(g.user["id"], f"homework:{row['id']}", 20)
        core.say("Sent to your tutor. +20 points", "Отправлено преподавателю. +20 очков")
        return back()

    @app.post("/homework/<int:item_id>/review")
    @core.login_required("tutor")
    def review(item_id):
        row = own(item_id)
        core.run("UPDATE homework SET grade=?, feedback=? WHERE id=?",
                 request.form.get("grade", "")[:20], request.form.get("feedback", "").strip(), row["id"])
        core.say("Feedback saved.", "Отзыв сохранён.")
        return back()

    @app.post("/homework/<int:item_id>/toggle")
    @core.login_required()
    def toggle(item_id):
        row = own(item_id)
        core.run("UPDATE homework SET done=1-done WHERE id=?", row["id"])
        if not row["done"] and not core.is_tutor():
            core.award(g.user["id"], f"homework:{row['id']}", 20)
        return back()

    @app.post("/homework/<int:item_id>/delete")
    @core.login_required("tutor")
    def delete_homework(item_id):
        row = own(item_id)
        core.run("DELETE FROM homework WHERE id=?", row["id"])
        core.remove_uploads(row["pdf_stored"], row["answer_stored"])
        return back()
