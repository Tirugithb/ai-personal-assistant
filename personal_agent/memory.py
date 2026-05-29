import json
import os

# 🔥 Get absolute path of current folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 🔥 Always point to SAME memory.json
MEMORY_FILE = os.path.join(BASE_DIR, "memory.json")


def load_memory():
    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except:
        return {}


def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)