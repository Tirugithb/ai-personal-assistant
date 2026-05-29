import requests

def analyze_email(subject, body):

    prompt = f"""
    Decide if this email needs a reply.

    Subject: {subject}

    Email:
    {body}

    Answer only with:

    REPLY
    TASK
    IGNORE
    """

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "llama3",
            "prompt": prompt,
            "stream": False
        }
    )

    result = response.json()["response"]

    return result.strip()