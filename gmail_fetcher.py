import imaplib
import email
from email.header import decode_header
import json
import os
from bs4 import BeautifulSoup   # NEW
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

IMAP_SERVER = "imap.gmail.com"
EMAIL_ACCOUNT = "sarvagyaofficial1@gmail.com"
APP_PASSWORD = os.getenv("gmail_password")

SAVE_PATH = r".\info\emails.json"
MAX_EMAILS = 10


def clean_header(value):
    if isinstance(value, bytes):
        decoded, charset = decode_header(value)[0]
        return decoded.decode(charset or "utf-8", errors="ignore")
    return value


def extract_text_from_html(html):
    """Convert HTML body to clean text."""
    soup = BeautifulSoup(html, "html.parser")
    return soup.get_text("\n", strip=True)


def get_body(message):
    """
    Prefer text/plain.
    If only HTML exists → convert to clean text.
    """
    text_body = None
    html_body = None

    if message.is_multipart():
        for part in message.walk():
            content_type = part.get_content_type()
            payload = part.get_payload(decode=True)

            if not payload:
                continue

            try:
                content = payload.decode("utf-8", errors="ignore")
            except:
                continue

            if content_type == "text/plain" and not text_body:
                text_body = content

            elif content_type == "text/html" and not html_body:
                html_body = content

    else:
        payload = message.get_payload(decode=True)
        if payload:
            try:
                content = payload.decode("utf-8", errors="ignore")
                if message.get_content_type() == "text/plain":
                    text_body = content
                else:
                    html_body = content
            except:
                pass

    # Priority: plain text > stripped HTML > empty
    if text_body:
        return text_body.strip()

    if html_body:
        return extract_text_from_html(html_body).strip()

    return ""


def fetch_latest_emails():
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_ACCOUNT, APP_PASSWORD)
    mail.select("inbox")

    
    today = datetime.now().strftime("%d-%b-%Y")
    status, messages = mail.search(None, f'(ON "{today}")')

    email_ids = messages[0].split()

    latest_ids = email_ids[-MAX_EMAILS:]
    results = []

    for eid in latest_ids[::-1]:
        _, msg_data = mail.fetch(eid, "(RFC822)")
        raw_msg = msg_data[0][1]
        msg = email.message_from_bytes(raw_msg)

        email_json = {
            "id": eid.decode(),
            "subject": clean_header(msg["Subject"]),
            "from": clean_header(msg.get("From")),
            "to": clean_header(msg.get("To")),
            "date": msg["Date"],
            "body": get_body(msg)  # ⬅️ clean text only
        }

        results.append(email_json)

    mail.logout()
    return results


if __name__ == "__main__":
    emails = fetch_latest_emails()

    os.makedirs(os.path.dirname(SAVE_PATH), exist_ok=True)

    with open(SAVE_PATH, "w", encoding="utf-8") as f:
        json.dump(emails, f, indent=4, ensure_ascii=False)

    print(f"Saved {len(emails)} emails to {SAVE_PATH}")
