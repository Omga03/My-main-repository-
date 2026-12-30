import io
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app

PW = "password123"


@pytest.fixture
def app(tmp_path):
    app = create_app(tmp_path)
    with app.app_context():
        app.add_user("teacher", PW, "tutor")
        app.add_user("anna", PW, "student")
        app.add_user("boris", PW, "student")
    return app


def token(client, path="/"):
    html = client.get(path, follow_redirects=True).get_data(as_text=True)
    return re.search(r'name="csrf" value="(\w+)"', html).group(1)


def login(app, name):
    client = app.test_client()
    client.post("/login", data={"username": name, "password": PW,
                                "csrf": token(client, "/login")})
    return client


def assign(client, content=b"%PDF-1.4 test", filename="lesson.pdf"):
    return client.post("/homework", data={
        "csrf": token(client), "student_id": "2", "title": "Past tense",
        "pdf": (io.BytesIO(content), filename)}, follow_redirects=True)


def test_requires_login(app):
    assert app.test_client().get("/homework").status_code == 302


def test_wrong_password(app):
    client = app.test_client()
    page = client.post("/login", data={"username": "anna", "password": "nope",
                                       "csrf": token(client, "/login")})
    assert "Wrong username" in page.get_data(as_text=True)


def test_post_without_csrf_rejected(app):
    assert login(app, "teacher").post("/students").status_code == 400


def test_student_cannot_use_tutor_actions(app):
    anna = login(app, "anna")
    assert anna.post("/students", data={"csrf": token(anna), "username": "x",
                                        "password": PW}).status_code == 403


def test_homework_flow_and_privacy(app):
    assert "Homework assigned" in assign(login(app, "teacher")).get_data(as_text=True)
    anna, boris = login(app, "anna"), login(app, "boris")
    assert "Past tense" in anna.get("/").get_data(as_text=True)
    assert anna.get("/homework/1/pdf").data.startswith(b"%PDF-")
    assert "Past tense" not in boris.get("/").get_data(as_text=True)
    assert boris.get("/homework/1/pdf").status_code == 404
    anna.post("/homework/1/toggle", data={"csrf": token(anna)})
    assert ">Done<" in anna.get("/homework").get_data(as_text=True)


def test_rejects_fake_pdf(app):
    page = assign(login(app, "teacher"), content=b"<html>", filename="bad.pdf")
    assert "not a PDF" in page.get_data(as_text=True)


def post(client, url, **data):
    return client.post(url, data={"csrf": token(client), **data}, follow_redirects=True)


def page(client, url):
    response = client.get(url)
    assert response.status_code == 200, url
    return response.get_data(as_text=True)


@pytest.mark.parametrize("lang", ["en", "ru"])
def test_every_page_renders(app, lang):
    for name in ("teacher", "anna"):
        client = login(app, name)
        post(client, "/language", lang=lang)
        for url in ("/", "/lessons", "/homework", "/quizzes", "/words", "/library",
                    "/messages", "/messages?student=2", "/settings"):
            page(client, url)


def test_lesson_times_follow_each_time_zone(app):
    teacher, anna = login(app, "teacher"), login(app, "anna")
    post(teacher, "/settings", tz="Asia/Bangkok")
    post(teacher, "/lessons", student_id="2", topic="Travel", starts="2027-01-10T18:00",
         minutes="60", weeks="2", link="javascript:alert(1)")
    text = page(anna, "/lessons")
    assert "10.01.2027 14:00" in text and "17.01.2027 14:00" in text
    assert "javascript:" not in text
    assert "DTSTART:20270110T110000Z" in page(anna, "/lessons/1/calendar.ics")
    assert login(app, "boris").get("/lessons/1/calendar.ics").status_code == 404


def test_quiz_is_graded_and_points_are_not_farmed(app):
    teacher, anna = login(app, "teacher"), login(app, "anna")
    post(teacher, "/quizzes", title="Verbs", source="She ___.\n* goes\n- go\n\nPast of buy?\n= bought")
    for _ in range(2):
        assert "2/2" in post(anna, "/quizzes/1", q0="goes", q1=" Bought. ").get_data(as_text=True)
    assert "<strong>9</strong>" in page(anna, "/")
    assert "Check this question" in post(teacher, "/quizzes", title="x", source="No answers").get_data(as_text=True)


def test_flashcards_leave_todays_pile(app):
    anna = login(app, "anna")
    post(anna, "/words", list="cat | кот | A cat.")
    assert "Left today: 1" in page(anna, "/words")
    post(anna, "/words/1/review", knew="1")
    assert "No cards due today" in page(anna, "/words")
    assert login(app, "boris").post("/words/1/review").status_code == 400


def test_private_library_item_and_messages(app):
    teacher = login(app, "teacher")
    post(teacher, "/library", student_id="2", title="Secret", course="A")
    post(teacher, "/messages", student="2", body="Hello Anna")
    assert "Hello Anna" in page(login(app, "anna"), "/messages")
    boris = login(app, "boris")
    assert "Secret" not in page(boris, "/library")
    assert "Hello Anna" not in page(boris, "/messages?student=2")


def test_homework_submit_and_feedback(app):
    teacher, anna = login(app, "teacher"), login(app, "anna")
    assign(teacher)
    post(anna, "/homework/1/submit", answer="I went home.")
    post(teacher, "/homework/1/review", grade="5", feedback="Great")
    assert "Great" in page(anna, "/homework")
    assert login(app, "boris").get("/homework/1/answer").status_code == 404


def test_login_is_rate_limited(app):
    client = app.test_client()
    csrf = token(client, "/login")
    codes = [client.post("/login", data={"csrf": csrf, "username": "anna", "password": "no"}).status_code
             for _ in range(6)]
    assert codes[-1] == 429


def test_password_reset_signs_out_old_session(app):
    teacher, anna = login(app, "teacher"), login(app, "anna")
    post(teacher, "/students/2/password", password="newpassword1")
    assert anna.get("/homework").status_code == 302


def test_old_database_is_upgraded_without_losing_data(tmp_path):
    import sqlite3
    old = sqlite3.connect(tmp_path / "site.db")
    old.executescript("""CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT, role TEXT);
        INSERT INTO users VALUES (1,'keep','x','tutor');""")
    old.close()
    create_app(tmp_path)
    row = sqlite3.connect(tmp_path / "site.db").execute("SELECT username, tz FROM users").fetchone()
    assert row == ("keep", "Europe/Moscow")


def test_every_unit_is_valid_and_its_answers_pass(app):
    from content import UNITS
    from features.learn import parse_quiz
    anna = login(app, "anna")
    for uid, unit in UNITS.items():
        answers = {f"q{i}": q["right"][0] for i, q in enumerate(parse_quiz(unit["quiz"]))}
        total = len(answers)
        text = post(anna, f"/learn/unit/{uid}", **answers).get_data(as_text=True)
        assert f"{total}/{total}" in text, uid
        page(anna, f"/learn/unit/{uid}/write")


def test_course_switching_and_writing_review(app):
    anna, teacher = login(app, "anna"), login(app, "teacher")
    post(anna, "/learn/track", track="work")
    assert "Polite requests" in page(anna, "/learn")
    body = "Dear Sam,\n" + "please " * 50 + "\nBest regards,\nAnna"
    post(anna, "/learn/unit/request/write", subject="Day off", body=body, action="send")
    post(teacher, "/writing/1/review", grade="A", feedback="Lovely email")
    assert "Lovely email" in page(anna, "/learn")
    assert "Lovely email" not in page(login(app, "boris"), "/learn")
    assert "Textbooks" in page(anna, "/books")
    page(anna, "/learn/travel/test")


def test_public_pages_need_no_account(app):
    client = app.test_client()
    for url in ("/", "/level-check", "/privacy", "/login"):
        page(client, url)
    assert client.get("/nope").status_code == 404
    csrf = token(client, "/level-check")
    text = client.post("/level-check", data={"csrf": csrf}).get_data(as_text=True)
    assert "0/12" in text and "Grammar basics" in text


def test_practice_pages(app):
    from content import DICTATION, FALSE_FRIENDS
    anna, teacher = login(app, "anna"), login(app, "teacher")
    for url in ("/practice", "/more", "/progress", "/practice/mistakes", "/practice/false-friends",
                "/practice/listening", "/practice/sounds?n=99", "/practice/letter"):
        page(anna, url)
    for url in ("/practice", "/more", "/practice/listening"):
        page(teacher, url)
    assert "Correct!" in post(anna, "/practice/listening", n="0", answer=DICTATION[0]).get_data(as_text=True)
    assert "Correct!" in post(anna, "/practice/sounds", n="0", answer="sheep").get_data(as_text=True)
    answers = {f"q{i}": item[2] for i, item in enumerate(FALSE_FRIENDS)}
    assert "wrong" not in post(anna, "/practice/false-friends", **answers).get_data(as_text=True).split("<form")[-1]


def test_mistakes_clear_after_two_right_answers(app):
    anna = login(app, "anna")
    post(anna, "/learn/unit/be", q0="are", q1="are", q2="I am very happy today")
    assert "She ___ a doctor." in page(anna, "/practice/mistakes")
    assert "She ___ a doctor." in page(login(app, "teacher"), "/")
    for _ in range(2):
        post(anna, "/practice/mistakes", id="1", q0="is")
    assert "Nothing to fix" in page(anna, "/practice/mistakes")


def test_letter_stays_sealed(app):
    anna = login(app, "anna")
    post(anna, "/practice/letter", body="secret wish")
    assert "secret wish" not in page(anna, "/practice/letter")
    assert "secret wish" not in page(login(app, "teacher"), "/")


def test_deleting_homework_removes_its_file(app, tmp_path):
    teacher = login(app, "teacher")
    assign(teacher)
    assert len(list((tmp_path / "uploads").iterdir())) == 1
    post(teacher, "/homework/1/delete")
    assert not list((tmp_path / "uploads").iterdir())


def test_all_500_drills_are_well_formed():
    from drills import LEVELS, drill
    from features.learn import norm
    seen = set()
    for level in LEVELS:
        for number in range(1, 101):
            questions = drill(level, number)
            assert len(questions) == 10, (level, number)
            assert questions == drill(level, number)
            for q in questions:
                assert q["right"] and "___" not in q["right"][0]
                if q["options"]:
                    matches = [o for o in q["options"] if norm(o) == norm(q["right"][0])]
                    assert len(matches) == 1 and len(set(q["options"])) == len(q["options"]) >= 3, q
            seen.add(str(questions))
    assert len(seen) == 500


def test_drill_scoring_and_level_lock(app):
    from drills import drill
    anna, teacher = login(app, "anna"), login(app, "teacher")
    answers = {f"q{i}": q["right"][0] for i, q in enumerate(drill("b1", 3))}
    assert "10/10" in post(anna, "/drills/b1/3", **answers).get_data(as_text=True)
    post(teacher, "/students/2/levels", level="a1")
    assert anna.get("/drills/b1/3").status_code == 403
    assert "A1 Beginner" in page(anna, "/drills?level=c1")
    assert anna.get("/drills/a1/101").status_code == 404


def test_chatgpt_lesson_preview_and_upload(app):
    teacher = login(app, "teacher")
    source = "```\n1. Capital?\n* Yes\n- No\n\nShe ___.\n= works\n\n> Nice to meet you.\n```"
    preview = post(teacher, "/quizzes", title="GPT", source=source, action="preview").get_data(as_text=True)
    assert "Nice to meet you." in preview and "No quizzes yet" in preview
    teacher.post("/quizzes", data={"csrf": token(teacher), "file": (io.BytesIO(source.encode()), "food.txt")})
    anna = login(app, "anna")
    assert "food" in page(anna, "/quizzes")
    assert "3/3" in post(anna, "/quizzes/1", q0="Yes", q1="works", q2="nice to meet you").get_data(as_text=True)


def test_call_rooms_are_private_and_invite_reaches_chat(app):
    teacher, anna, boris = login(app, "teacher"), login(app, "anna"), login(app, "boris")
    import re
    rooms = [set(re.findall(r"SayIt-\w+", page(c, "/calls"))) for c in (anna, boris)]
    assert len(rooms[0] & rooms[1]) == 1  # only the class room is shared
    post(teacher, "/calls/invite/2")
    assert "Join me on a video call" in page(anna, "/messages")
    assert anna.get("/messages/latest?student=3").get_json()["latest"] == 1
    assert boris.get("/messages/latest").get_json()["latest"] == 0


def test_own_course_unit(app):
    teacher, anna = login(app, "teacher"), login(app, "anna")
    post(teacher, "/courses/build", course="Pets", title="Cats", quiz="A cat ___.\n= purrs", task="Describe a pet", words="10")
    assert "Cats" in page(anna, "/learn")
    assert "1/1" in post(anna, "/learn/unit/c1", q0="purrs").get_data(as_text=True)
    page(anna, "/learn/unit/c1/write")
    assert anna.get("/courses/build").status_code == 403
    post(teacher, "/courses/1/delete")
    assert anna.get("/learn/unit/c1").status_code == 404


def test_prices_reports_and_roleplay(app):
    teacher, anna = login(app, "teacher"), login(app, "anna")
    assert "<h2>Prices</h2>" not in page(app.test_client(), "/")
    post(teacher, "/prices", prices="1 lesson: 1000")
    assert "1 lesson: 1000" in page(app.test_client(), "/")
    post(anna, "/drills/a1/1/report", note="odd sentence")
    assert "odd sentence" in page(teacher, "/")
    page(anna, "/practice/roleplay/cafe")


def test_email_notices_and_reminders(app, monkeypatch):
    import time
    from datetime import UTC, datetime, timedelta

    import notify
    from features.extras import send_reminders
    sent = []
    monkeypatch.setenv("SMTP_HOST", "mail.invalid")
    monkeypatch.setattr(notify, "deliver", lambda to, subject, body: sent.append((to, subject)))
    teacher, anna = login(app, "teacher"), login(app, "anna")
    post(anna, "/settings", tz="UTC", email="anna@example.com")
    assert "looks wrong" in post(anna, "/settings", email="a@b").get_data(as_text=True)
    post(teacher, "/settings", tz="UTC")
    soon = (datetime.now(UTC) + timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M")
    post(teacher, "/lessons", student_id="2", topic="Soon", starts=soon)
    with app.app_context():
        assert send_reminders() == 1
        assert send_reminders() == 0
    post(teacher, "/messages", student="2", body="hi")
    time.sleep(0.2)
    assert [to for to, _ in sent] == ["anna@example.com"] * 2


def test_video_signals_are_private(app):
    teacher, anna, boris = login(app, "teacher"), login(app, "anna"), login(app, "boris")
    teacher.post("/video/2/signal", data={"csrf": token(teacher), "data": "{}", "fresh": "1"})
    assert len(anna.get("/video/2/signal").get_json()) == 1
    assert teacher.get("/video/2/signal").get_json() == []
    assert boris.get("/video/2/signal").status_code == 404
    assert boris.get("/video/2").status_code == 404
