def analyze_log(log_text):

    if not log_text:
        return "unknown"

    log = log_text.lower()

    # Device issues
    if "device not found" in log:
        return "restart_device"

    if "device offline" in log:
        return "restart_device"

    if "no devices/emulators found" in log:
        return "restart_adb"

    # Appium issues
    if "appium server not running" in log:
        return "restart_appium"

    if "cannot connect to appium" in log:
        return "restart_appium"

    # Timeout errors
    if "timeout" in log:
        return "retry"

    if "element not found" in log:
        return "retry"

    # APK install problems
    if "install_failed" in log:
        return "reinstall_app"

    return "unknown"