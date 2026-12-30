"""Optional email notices. Off until SMTP_HOST is set on the server."""
import os
import smtplib
import threading
from email.message import EmailMessage


def enabled():
    return bool(os.environ.get("SMTP_HOST"))


def deliver(to, subject, body):
    message = EmailMessage()
    message["From"] = os.environ.get("SMTP_FROM") or os.environ.get("SMTP_USER", "")
    message["To"], message["Subject"] = to, subject
    message.set_content(body)
    with smtplib.SMTP_SSL(os.environ["SMTP_HOST"], int(os.environ.get("SMTP_PORT", "465")), timeout=15) as smtp:
        smtp.login(os.environ.get("SMTP_USER", ""), os.environ.get("SMTP_PASSWORD", ""))
        smtp.send_message(message)


def send(user, subject, body):
    """Fire and forget, so a slow mail server never blocks a page."""
    if not (enabled() and user and user["email"]):
        return

    def work():
        try:
            deliver(user["email"], subject, body)
        except (OSError, smtplib.SMTPException) as error:
            print(f"email failed: {type(error).__name__}")

    link = os.environ.get("SITE_URL", "")
    body = f"{body}\n{link}".strip()
    threading.Thread(target=work, daemon=True).start()
