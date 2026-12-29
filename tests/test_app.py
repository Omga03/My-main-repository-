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
    assert app.test_client().get("/").status_code == 302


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
    assert "Done / Готово" in anna.get("/").get_data(as_text=True)


def test_rejects_fake_pdf(app):
    page = assign(login(app, "teacher"), content=b"<html>", filename="bad.pdf")
    assert "not a PDF" in page.get_data(as_text=True)
