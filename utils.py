import os
import sys

# Універсальна функція для пошуку файлів і папок
def resource_path(relative_path):

    try:
        base_path = sys._MEIPASS  # коли програма запакована в exe
    except Exception:
        base_path = os.path.abspath(".")  # звичайний запуск

    return os.path.join(base_path, relative_path)


# Основні константи

FILES_DIR = resource_path(os.path.join("files"))
CATALOGS_DIR = os.path.join(FILES_DIR, "catalogs")
MESSAGES_DIR = os.path.join(FILES_DIR, "messages")

NAMEUSER = os.path.join(FILES_DIR, "nameuser.txt")
ASK_FILE = os.path.join(FILES_DIR, "ask.txt")
US_BOOK = os.path.join(FILES_DIR, "us_book.txt")
INPUT_TXT = os.path.join(FILES_DIR, "input.txt")
CLOSE_TXT = os.path.join(FILES_DIR, "close.txt")
OUT_TXT = os.path.join(FILES_DIR, "out.txt")

MESSAGES_INDEX = os.path.join(FILES_DIR, "messages_index.txt")

# Константи програми
MAX_USERS = 8
LEVELS = {1: "Minimal", 2: "Medium", 3: "Full"}
A_GLOBAL = 4
T_SECONDS = 600  # 10 хвилин
R_DECIMALS = 12
MIN_RSA_BITS = 512


# Функція для створення базових файлів
def ensure_files():
    os.makedirs(FILES_DIR, exist_ok=True)
    os.makedirs(CATALOGS_DIR, exist_ok=True)
    os.makedirs(MESSAGES_DIR, exist_ok=True)

    if not os.path.exists(NAMEUSER):
        with open(NAMEUSER, "w", encoding="utf-8") as f:
            f.write(f"admin|adm1nPass|3|{A_GLOBAL}\n")

    if not os.path.exists(ASK_FILE):
        with open(ASK_FILE, "w", encoding="utf-8") as f:
            f.write("Скільки буде 2+2?|4\nСтолиця України?|Київ\n")

    if not os.path.exists(US_BOOK):
        open(US_BOOK, "a", encoding="utf-8").close()

    if not os.path.exists(INPUT_TXT):
        with open(INPUT_TXT, "w", encoding="utf-8") as f:
            f.write("Sample input text\n")

    if not os.path.exists(MESSAGES_INDEX):
        open(MESSAGES_INDEX, "a", encoding="utf-8").close()


# Доступ користувачів
def permissions_marks(user):
    lvl = user["level"]

    if lvl == 3:
        return {
            "choose_catalog": True,
            "choose_file": True,
            "create_file": True,
            "edit_file": True,
            "read_file": True,
            "read_message": True,
            "manage_users": True,
            "delete_message": True
        }

    elif lvl == 2:
        return {
            "choose_catalog": True,
            "choose_file": True,
            "create_file": True,
            "edit_file": True,
            "read_file": True,
            "read_message": True,
            "manage_users": False,
            "delete_message": False
        }

    else:
        return {
            "choose_catalog": True,
            "choose_file": True,
            "create_file": False,
            "edit_file": False,
            "read_file": True,
            "read_message": False,
            "manage_users": False,
            "delete_message": False
        }
