import subprocess
import os


def run_script(script_name):

    # Check if script exists
    if not os.path.exists(script_name):

        return {
            "status": "error",
            "message": f"Script not found: {script_name}"
        }

    try:

        result = subprocess.run(
            ["python", script_name],
            capture_output=True,
            text=True
        )

        # Combine logs for analysis
        full_log = (result.stdout or "") + "\n" + (result.stderr or "")

        if result.returncode == 0:

            return {
                "status": "success",
                "output": full_log
            }

        else:

            return {
                "status": "failed",
                "error": full_log
            }

    except Exception as e:

        return {
            "status": "error",
            "message": str(e)
        }