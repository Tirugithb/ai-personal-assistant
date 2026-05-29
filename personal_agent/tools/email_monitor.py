import imaplib
import email
import os

IMAP_SERVER = "outlook.office365.com"

EMAIL_ACCOUNT = os.getenv("EMAIL_USER")
PASSWORD = os.getenv("EMAIL_PASS")


def check_inbox():

    mail = imaplib.IMAP4_SSL(IMAP_SERVER)

    mail.login(EMAIL_ACCOUNT, PASSWORD)

    mail.select("inbox")

    status, messages = mail.search(None, "UNSEEN")

    email_ids = messages[0].split()

    new_emails = []

    for e_id in email_ids:

        status, msg_data = mail.fetch(e_id, "(RFC822)")

        raw_email = msg_data[0][1]

        msg = email.message_from_bytes(raw_email)

        subject = msg.get("subject", "")
        sender = msg.get("from", "")

        body = ""

        if msg.is_multipart():

            for part in msg.walk():

                if part.get_content_type() == "text/plain":

                    payload = part.get_payload(decode=True)

                    if payload:
                        body = payload.decode(errors="ignore")

        else:

            payload = msg.get_payload(decode=True)

            if payload:
                body = payload.decode(errors="ignore")

        new_emails.append({
            "subject": subject,
            "sender": sender,
            "body": body
        })

    mail.logout()

    return new_emails