import time
from datetime import datetime
from memory import load_memory
import smtplib
from email.mime.text import MIMEText


# ================= CONFIGURATION =================

CHECK_INTERVAL = 3600   # check every 1 hour

# Corporate SMTP configuration
SMTP_SERVER = "mail.medtronic.com"
SMTP_PORT = 25

SMTP_USER = None
SMTP_PASS = None

SMTP_USE_TLS = False

MAIL_FROM = "tirumala.manda@medtronic.com"
MAIL_TO = "tirumala.manda@medtronic.com"


# Stores previous alert state to avoid repeated emails
last_alert_state = None


# ================= EMAIL FUNCTION =================

def send_email_alert(message):

    subject = "⚠ Personal Agent Task Alert"

    msg = MIMEText(message)

    msg["Subject"] = subject
    msg["From"] = MAIL_FROM
    msg["To"] = MAIL_TO

    try:

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

        if SMTP_USE_TLS:
            server.starttls()

        if SMTP_USER and SMTP_PASS:
            server.login(SMTP_USER, SMTP_PASS)

        server.sendmail(
            MAIL_FROM,
            [MAIL_TO],
            msg.as_string()
        )

        server.quit()

        print("📧 Email alert sent.")

    except Exception as e:

        print("Email error:", e)


# ================= TASK CHECK ENGINE =================

def check_tasks():

    global last_alert_state

    memory = load_memory()

    if memory.get("plan_status") != "approved":
        return

    steps = memory.get("active_plan", [])
    today = datetime.today().date()

    overdue = []
    urgent = []

    for step in steps:

        if step["status"] == "completed":
            continue

        if step["due_date"]:

            due_date = datetime.strptime(
                step["due_date"], "%Y-%m-%d"
            ).date()

            days_remaining = (due_date - today).days

            if days_remaining < 0:

                overdue.append(
                    (step, abs(days_remaining))
                )

            elif days_remaining <= 3:

                urgent.append(
                    (step, days_remaining)
                )

    # Snapshot state to avoid duplicate alerts
    current_state = {
        "overdue": [step["step_number"] for step, _ in overdue],
        "urgent": [step["step_number"] for step, _ in urgent]
    }

    # Only alert if state changed
    if current_state != last_alert_state:

        last_alert_state = current_state

        alert_message = "\n⚠ TASK ALERT\n\n"

        if overdue:

            alert_message += "🔴 OVERDUE TASKS\n\n"

            for step, days in overdue:

                alert_message += (
                    f"Step {step['step_number']} "
                    f"(Overdue by {days} days)\n"
                )

                alert_message += (
                    step["description"] + "\n\n"
                )

        if urgent:

            alert_message += "🟠 URGENT TASKS\n\n"

            for step, days in urgent:

                alert_message += (
                    f"Step {step['step_number']} "
                    f"(Due in {days} days)\n"
                )

                alert_message += (
                    step["description"] + "\n\n"
                )

        if not overdue and not urgent:

            alert_message += "✓ No urgent or overdue tasks."

        print(alert_message)

        # Send email notification
        send_email_alert(alert_message)


# ================= BACKGROUND DAEMON =================

def run_daemon():

    print("======================================")
    print("Personal Agent Background Monitor")
    print("Monitoring plan deadlines...")
    print("======================================\n")

    while True:

        check_tasks()

        time.sleep(CHECK_INTERVAL)


# ================= ENTRY POINT =================

if __name__ == "__main__":

    run_daemon()