# English Lessons

A tutoring portal for one tutor and their students, in English or Russian:
lessons with time zones and calendar export, homework with answers and feedback,
auto-graded quizzes, spaced-repetition flashcards with audio, a lesson library,
text and voice chat, streaks and points, a public front page and level check, and extra practice tools.

## Run

    pip install -r requirements.txt
    flask --app app create-tutor YOURNAME
    flask --app app run

## Email (optional)

Set `SMTP_HOST`, `SMTP_PORT` (default 465), `SMTP_USER`, `SMTP_PASSWORD`, `SITE_URL`,
then run `flask --app app send-reminders` every hour.

## Test

    pip install pytest
    pytest -q

Accounts, uploads and the secret key live in `instance/`, which is never committed.
On a live HTTPS host, set `COOKIE_SECURE=1`.

## Not built yet

Deployment, push notifications, payments.
Voice recording needs HTTPS (or localhost).
