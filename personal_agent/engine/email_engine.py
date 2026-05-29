from tools.email_monitor import check_inbox
from tools.email_analyzer import analyze_email
from tools.email_sender import send_email


def process_emails():

    emails = check_inbox()

    for e in emails:

        decision = analyze_email(e["subject"], e["body"])

        if decision == "REPLY":

            reply = "Thanks for your email. I will get back shortly."

            send_email(
                e["sender"],
                "Re: " + e["subject"],
                reply
            )

            print("Replied to:", e["sender"])

        elif decision == "TASK":

            print("Task detected:", e["subject"])

        else:

            print("Monitoring email:", e["subject"])