from tools.email_sender import send_email

result = send_email(
    "tirumala.manda@medtronic.com",
    "AI Agent Test",
    "This email was sent by AI agent."
)
print(result)