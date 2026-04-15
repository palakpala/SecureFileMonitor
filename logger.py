from datetime import datetime
from config import LOG_FILE, SENSITIVE_FOLDERS, ALLOWED_PATHS
import getpass
import os
from colorama import Fore, Style, init

init(autoreset=True)

def is_sensitive(path):
    return any(folder in path for folder in SENSITIVE_FOLDERS)

def is_authorized(path):
    return any(folder in path for folder in ALLOWED_PATHS)

def get_color(event_type):
    if "CREATED" in event_type:
        return Fore.GREEN
    elif "MODIFIED" in event_type:
        return Fore.BLUE
    elif "DELETED" in event_type:
        return Fore.RED
    elif "INTEGRITY" in event_type:
        return Fore.MAGENTA
    elif "BULK" in event_type:
        return Fore.YELLOW
    else:
        return Fore.WHITE

def log_event(event_type, path):
    time_now = datetime.now().strftime("%H:%M:%S")
    user = getpass.getuser()
    process_id = os.getpid()

    alert_msg = ""

    if is_sensitive(path):
        alert_msg += "⚠️ Sensitive | "

    if not is_authorized(path):
        alert_msg += "🚨 Unauthorized | "

    log = f"[{time_now}] {event_type} → {path} | 👤 {user} | ⚙️ PID:{process_id} | {alert_msg}"

    # Save to file (plain)
    with open(LOG_FILE, "a") as f:
        f.write(log + "\n")

    # Print with color
    color = get_color(event_type)
    print(color + "📌 " + log + Style.RESET_ALL)