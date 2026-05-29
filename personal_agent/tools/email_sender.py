import smtplib
from email.mime.text import MIMEText

SMTP_SERVER = "mail.medtronic.com"
SMTP_PORT = 25

MAIL_FROM = "tirumala.manda@medtronic.com"


def send_email(to, subject, body):

    msg = MIMEText(body)

    msg["Subject"] = subject
    msg["From"] = MAIL_FROM
    msg["To"] = to

    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)

    server.sendmail(MAIL_FROM, [to], msg.as_string())

    server.quit()

    return "Email sent"