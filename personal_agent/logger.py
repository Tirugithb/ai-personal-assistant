import json
from datetime import datetime

def log_tool_execution(tool, result):

    log = {
        "tool": tool,
        "result": result
    }

    print(log)

def log_interaction(user_input, agent_output):
    log = {
        "time": datetime.now().isoformat(),
        "input": user_input,
        "output": agent_output
    }

    with open("agent_logs.jsonl", "a") as f:
        f.write(json.dumps(log) + "\n")

