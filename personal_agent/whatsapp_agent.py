from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import json
from openai import OpenAI

app = Flask(__name__)

# 🔑 OpenAI client
client = OpenAI()

# 📂 Load memory.json
with open("memory.json") as f:
    memory = json.load(f)

# 🧠 Store chat history
chat_history = {}

# 🔢 Limit replies (safety)
chat_count = {}

def normalize(num):
    return num.replace("whatsapp:", "").strip()


# 🤖 AI Reply Function
def generate_reply(sender, text):

    # Initialize
    if sender not in chat_history:
        chat_history[sender] = []
        chat_count[sender] = 0

    chat_count[sender] += 1

    # ❌ Stop after 4 replies (safety)
    if chat_count[sender] > 4:
        return "Work lo busy unna… konchem tarvata proper ga matladham ❤️"

    # Save user message
    chat_history[sender].append(f"User: {text}")

    history = "\n".join(chat_history[sender][-5:])

    # 🧠 Smart fallback (important cases)
    lower_text = text.lower()

    if "start" in lower_text:
        return "Inko 30 mins lo start avutha 😊"

    if "where" in lower_text:
        return "Office lo unna 😊 almost done"

    if "late" in lower_text or "why" in lower_text:
        return "Sorry ra late ayindi 😅 work konchem hectic"

    # 🤖 AI Prompt
    prompt = f"""
You are Tiru chatting on WhatsApp.

Style:
- Casual
- Telugu + English mix
- Short replies
- Friendly and caring ❤️
- Sound like a real human (not AI)

Rules:
- Understand context from previous messages
- Assume conversation is about work/home if unclear
- Do NOT give long replies
- Do NOT sound robotic

Conversation:
{history}

New message:
{text}

Reply:
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )

    reply = response.choices[0].message.content.strip()

    # Save AI reply
    chat_history[sender].append(f"AI: {reply}")

    return reply


# 📩 WhatsApp Webhook
@app.route("/whatsapp", methods=["POST"])
def whatsapp_reply():

    incoming_msg = request.values.get("Body", "").strip()
    sender = normalize(request.values.get("From"))

    auto_contacts = [normalize(x) for x in memory.get("auto_reply_contacts", [])]

    print("Incoming:", incoming_msg)
    print("Sender:", sender)
    print("Allowed:", auto_contacts)

    # ❌ Ignore unknown numbers
    if sender not in auto_contacts:
        print("Ignored:", sender)
        return str(MessagingResponse())

    # 🤖 Generate reply
    reply_text = generate_reply(sender, incoming_msg)

    msg = MessagingResponse()
    msg.message(reply_text)

    return str(msg)


# ▶ Run server
if __name__ == "__main__":
    print("Starting WhatsApp Agent...")
    app.run(port=5000, debug=True)