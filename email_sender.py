import os
import smtplib
from email.message import EmailMessage

SMTP_EMAIL = os.getenv("SMTP_EMAIL", "ritikashukla.allen@gmail.com")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))


def send_resume(to_email: str, resume_file):
    """Send shortlisted resume via Gmail App Password"""
    if not SMTP_PASSWORD:
        raise RuntimeError("SMTP_PASSWORD not set")

    msg = EmailMessage()
    msg["Subject"] = "ATS Shortlisted Resume"
    msg["From"] = SMTP_EMAIL
    msg["To"] = to_email
    msg.set_content(
        "Hello,\n\nThis resume has been shortlisted by our ATS system.\n\nRegards,\nRitika Shukla"
    )

    filename = resume_file.name
    file_bytes = resume_file.getvalue()
    msg.add_attachment(
        file_bytes,
        maintype="application",
        subtype="pdf" if filename.lower().endswith(".pdf") else "octet-stream",
        filename=filename
    )

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.ehlo()
        server.starttls()
        server.login(SMTP_EMAIL, SMTP_PASSWORD)
        server.send_message(msg)

    return True
