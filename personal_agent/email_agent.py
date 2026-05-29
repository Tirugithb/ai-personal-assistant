import time
from engine.email_engine import process_emails


while True:

    process_emails()

    time.sleep(60)