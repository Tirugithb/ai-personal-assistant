import json

HISTORY_FILE = "history.json"

def load_history():
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except:
        return []

def save_history(history):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=2)

def add_to_history(role, content):
    history = load_history()
    history.append({
        "role": role,
        "content": content
    })
    save_history(history)

def get_last_agent_message():
    history = load_history()
    for message in reversed(history):
        if message["role"] == "agent":
            return message["content"]
    return None

def clear_history():
    with open(HISTORY_FILE, "w") as f:
        json.dump([], f, indent=2)