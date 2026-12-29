# English Lessons

A small tutoring portal: tutor and student logins, homework with PDF uploads, mark as done.

## Run

    pip install -r requirements.txt
    flask --app app create-tutor YOURNAME
    flask --app app run

## Test

    pip install pytest
    pytest -q

Accounts, uploads and the secret key live in `instance/`, which is never committed.
On a live HTTPS host, set `COOKIE_SECURE=1`.

## Not built yet

Lesson scheduling, quizzes, speech videos, password changes, login rate limiting, deployment.
