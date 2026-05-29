from tools.run_script import run_script
from tools.device_status import device_status
from tools.device_controller import get_devices, restart_device, install_apk
from logger import log_interaction


def execute_tool(tool_name, args=None):

    try:

        # -----------------------------
        # Run automation script
        # -----------------------------
        if tool_name == "run_script":

            if not args:
                return {"error": "Script name not provided"}

            result = run_script(args)

            log_interaction(
                f"run script {args}",
                {"result": result}
            )

            return result


        # -----------------------------
        # Device status
        # -----------------------------
        if tool_name == "device_status":

            result = device_status()

            log_interaction(
                "device status check",
                {"result": result}
            )

            return result


        # -----------------------------
        # Get connected devices
        # -----------------------------
        if tool_name == "get_devices":

            result = get_devices()

            log_interaction(
                "get devices",
                {"result": result}
            )

            return result


        # -----------------------------
        # Restart device
        # -----------------------------
        if tool_name == "restart_device":

            if not args:
                return {"error": "Device ID required"}

            result = restart_device(args)

            log_interaction(
                f"restart device {args}",
                {"result": result}
            )

            return result


        # -----------------------------
        # Install APK
        # -----------------------------
        if tool_name == "install_apk":

            if not args or len(args) != 2:
                return {"error": "install_apk requires [device_id, apk_path]"}

            device_id, apk = args

            result = install_apk(device_id, apk)

            log_interaction(
                f"install apk {apk} on {device_id}",
                {"result": result}
            )

            return result


        # -----------------------------
        # Unknown tool
        # -----------------------------
        return {"error": f"Unknown tool: {tool_name}"}


    except Exception as e:

        return {
            "error": "Tool execution failed",
            "details": str(e)
        }