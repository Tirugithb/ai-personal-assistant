from tools.email_monitor import check_inbox

emails = check_inbox()

if not emails:
    print("No new emails")

for e in emails:

    print("Sender:", e["sender"])
    print("Subject:", e["subject"])
    print("Body:", e["body"][:200])
    print("----------------------")