from registry import read_users
from logger import log_action

def check_login(username, password):
    users = read_users()
    for u in users:
        if u["username"] == username and u["password"] == password:
            log_action(username, "login", "success")
            return u
    log_action(username, "login", "fail")
    return None
