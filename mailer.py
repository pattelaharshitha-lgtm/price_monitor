import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

def send_alert(to_email: str, title: str, old_price: str, new_price: str, summary: str):
    sender = os.getenv("EMAIL_USER")
    password = os.getenv("EMAIL_PASS")

    if not sender or not password or not to_email:
        return False

    msg = EmailMessage()
    msg["Subject"] = f"Price Drop Alert: {title}"
    msg["From"] = sender
    msg["To"] = to_email
    msg.set_content(
        f"Product: {title}\n"
        f"Old Price: {old_price}\n"
        f"New Price: {new_price}\n\n"
        f"AI Summary:\n{summary}\n"
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, password)
        smtp.send_message(msg)
    return True