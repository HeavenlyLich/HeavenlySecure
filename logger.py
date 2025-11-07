from datetime import datetime
from utils import US_BOOK

def log_action(username, action, details=""):
    ts = datetime.utcnow().isoformat() + "Z"
    with open(US_BOOK, "a", encoding="utf-8") as f:
        f.write(f"{ts}|{username}|{action}|{details}\n")
