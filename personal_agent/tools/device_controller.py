import subprocess


# -----------------------------
# Get connected devices
# -----------------------------
def get_devices():

    try:

        result = subprocess.run(
            ["adb", "devices"],
            capture_output=True,
            text=True
        )

        if result.returncode != 0:
            return {"error": result.stderr}

        return {
            "status": "success",
            "devices": result.stdout
        }

    except Exception as e:
        return {"error": str(e)}


# -----------------------------
# Restart device
# -----------------------------
def restart_device(device_id):

    try:

        result = subprocess.run(
            ["adb", "-s", device_id, "reboot"],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            return {"status": "success", "message": f"Device {device_id} restarting"}

        else:
            return {"status": "failed", "error": result.stderr}

    except Exception as e:
        return {"error": str(e)}


# -----------------------------
# Install APK
# -----------------------------
def install_apk(device_id, apk_path):

    try:

        result = subprocess.run(
            ["adb", "-s", device_id, "install", apk_path],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            return {
                "status": "success",
                "output": result.stdout
            }

        else:
            return {
                "status": "failed",
                "error": result.stderr
            }

    except Exception as e:
        return {"error": str(e)}