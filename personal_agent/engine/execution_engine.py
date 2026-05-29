from tools.tool_executor import execute_tool
from memory import load_memory, save_memory
from logger import log_interaction


def run_execution_cycle():

    memory = load_memory()

    if memory.get("plan_status") != "approved":
        return {"status": "no_active_plan"}

    steps = memory.get("active_plan", [])

    for step in steps:

        if step["status"] != "completed":

            description = step["description"].lower()

            result = None

            # Detect tool based on step description
            if "run script" in description:
                parts = description.split()
                script_name = parts[-1]
                result = execute_tool("run_script", script_name)

            elif "check device" in description:
                result = execute_tool("device_status")

            else:
                result = "No automation tool matched."

            # Log execution
            log_interaction(description, {"result": result})

            # Mark step complete
            step["status"] = "completed"

            memory["active_plan"] = steps
            save_memory(memory)

            return {
                "status": "step_executed",
                "step": step["step_number"],
                "result": result
            }

    return {"status": "plan_completed"}

def run_full_execution():

    results = []

    while True:

        result = run_execution_cycle()

        results.append(result)

        if result.get("status") == "plan_completed":
            break

    return results