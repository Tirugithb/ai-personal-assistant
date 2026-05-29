import requests
import json


def route_tool(user_input):

    router_prompt = f"""
You are an AI tool router.

Your job is to decide which tool should be used.

Available tools:

1. run_script
Use when the user wants to run automation scripts or tests.

Example:
User: run automation tests
Return:
{{"tool":"run_script","args":"automation_test.py"}}


2. device_status
Use when the user asks about device status, device health, or connected devices.

Example:
User: check device status
Return:
{{"tool":"device_status","args":null}}


3. get_devices
Use when the user asks to list tablets, phones, or connected devices.

Example:
User: show connected devices
Return:
{{"tool":"get_devices","args":null}}


4. restart_device
Use when the user asks to reboot or restart a device.

Example:
User: restart device R9YT12345
Return:
{{"tool":"restart_device","args":"R9YT12345"}}


5. install_apk
Use when the user asks to install an APK on a device.

Example:
User: install apk R9YT12345 app.apk
Return:
{{"tool":"install_apk","args":["R9YT12345","app.apk"]}}


Return ONLY JSON in this format:

{{
 "tool": "tool_name",
 "args": argument_or_null
}}

User request:
{user_input}
"""

    try:

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": router_prompt,
                "stream": False
            }
        )

        result = response.json()
        text = result.get("response", "").strip()

        tool_data = json.loads(text)

        # -----------------------------
        # SAFETY FILTER
        # -----------------------------

        allowed_tools = [
            "run_script",
            "device_status",
            "get_devices",
            "restart_device",
            "install_apk"
        ]

        if tool_data.get("tool") not in allowed_tools:
            return None

        return tool_data

    except:
        return None