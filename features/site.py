"""Public pages: front page, level check, privacy, not found."""
from flask import render_template, request

import core
from content import COURSES, PLACEMENT
from features.learn import norm, parse_quiz


def register(app):
    @app.route("/level-check", methods=["GET", "POST"])
    def level_check():
        questions = parse_quiz(PLACEMENT)
        result = None
        if request.method == "POST":
            # Questions run from easiest to hardest, three per band. Nothing is stored.
            marks = [norm(request.form.get(f"q{i}", "")) in map(norm, q["right"])
                     for i, q in enumerate(questions)]
            track = "college"
            for band, name in enumerate(("basics", "school")):
                if sum(marks[band * 4:band * 4 + 4]) < 3:
                    track = name
                    break
            result = (sum(marks), len(marks), core.tr(*COURSES[track]["name"]))
        return render_template("level.html", questions=questions, result=result)

    @app.get("/privacy")
    def privacy():
        return render_template("privacy.html")

    @app.errorhandler(404)
    def not_found(_):
        return render_template("404.html"), 404
