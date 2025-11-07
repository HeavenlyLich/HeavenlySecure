import os
from rsa_tool import rsa_encrypt_file, rsa_decrypt_file, gen_rsa_keys
from utils import MESSAGES_DIR, MESSAGES_INDEX, permissions_marks, FILES_DIR
from logger import log_action

def handle_rsa_menu(user):
    perms = permissions_marks(user)
    os.makedirs(MESSAGES_DIR, exist_ok=True)

    while True:
        print("\n=== Робота з RSA повідомленнями ===")
        print(f"Користувач: {user['username']} (рівень {user['level']})\n")

        print(f"1. Зашифрувати нове повідомлення ({'+' if perms['create_file'] else '-'})")
        print(f"2. Обрати зашифроване повідомлення ({'+' if perms['read_file'] else '-'})")
        print(f"3. Прочитати зашифроване повідомлення ({'+' if perms['read_message'] else '-'})")
        print(f"4. Видалити зашифроване повідомлення ({'+' if perms['delete_message'] else '-'})")
        print("5. Назад у головне меню")

        choice = input("\nОберіть дію: ").strip()

        if choice == "1":
            if not perms["create_file"]:
                print("Немає прав створювати зашифровані повідомлення.")
                continue
            encrypt_new_message(user)

        elif choice == "2":
            list_messages()

        elif choice == "3":
            if not perms["read_file"]:
                print("Немає прав читати повідомлення.")
                continue
            read_message(user)

        elif choice == "4":
            if not perms["delete_message"]:
                print("Лише адміністратор може видаляти повідомлення.")
                continue
            delete_message(user)

        elif choice == "5":
            return

        else:
            print("Невірний вибір.")

def encrypt_new_message(user):
    text = input("Введіть повідомлення для шифрування: ").strip()
    if not text:
        print("Повідомлення не може бути порожнім.")
        return

    # === дзеркало: записуємо оригінал у input.txt ===
    os.makedirs(FILES_DIR, exist_ok=True)
    input_file = os.path.join(FILES_DIR, "input.txt")
    with open(input_file, "w", encoding="utf-8") as f:
        f.write(text)

    msg_id = next_message_id()
    msg_file = os.path.join(MESSAGES_DIR, f"msg_{msg_id}.bin")
    temp_input = os.path.join(MESSAGES_DIR, f"msg_{msg_id}_input.txt")

    with open(temp_input, "w", encoding="utf-8") as f:
        f.write(text)

    pub_key = "public.pem"
    priv_key = "private.pem"
    if not os.path.exists(pub_key) or not os.path.exists(priv_key):
        gen_rsa_keys(12)

    rsa_encrypt_file(pub_key, in_path=temp_input, out_path=msg_file)

    # === дзеркало: копіюємо останній шифр у close.txt ===
    close_file = os.path.join(FILES_DIR, "close.txt")
    with open(msg_file, "rb") as src, open(close_file, "wb") as dst:
        dst.write(src.read())

    with open(MESSAGES_INDEX, "a", encoding="utf-8") as f:
        f.write(f"{msg_id}|{user['username']}|{os.path.basename(msg_file)}\n")

    os.remove(temp_input)
    log_action(user["username"], "encrypt_message", f"id={msg_id}")
    print(f"Повідомлення {msg_id} зашифровано й збережено.")


def list_messages():
    if not os.path.exists(MESSAGES_INDEX):
        print("Повідомлень ще немає.")
        return
    with open(MESSAGES_INDEX, "r", encoding="utf-8") as f:
        lines = f.readlines()
    if not lines:
        print("Повідомлень немає.")
        return
    print("\n=== Доступні повідомлення ===")
    for line in lines:
        msg_id, user, path = line.strip().split("|")
        print(f"ID: {msg_id} | Автор: {user} | Файл: {os.path.basename(path)}")

def read_message(user):
    msg_id = input("Введіть ID повідомлення для читання: ").strip()
    if not msg_id:
        print("Не вказано ID.")
        return

    path = find_message_file(msg_id)
    if not path:
        print("Повідомлення не знайдено.")
        return

    out_path = os.path.join(MESSAGES_DIR, f"msg_{msg_id}_decrypted.txt")
    priv_key = "private.pem"

    rsa_decrypt_file(priv_key, in_path=path, out_path=out_path)

    # === дзеркало: копіюємо останнє розшифроване повідомлення в out.txt ===
    os.makedirs(FILES_DIR, exist_ok=True)
    out_file = os.path.join(FILES_DIR, "out.txt")
    with open(out_path, "r", encoding="utf-8") as src, open(out_file, "w", encoding="utf-8") as dst:
        dst.write(src.read())

    print("\n=== Розшифроване повідомлення ===")
    with open(out_path, "r", encoding="utf-8") as f:
        print(f.read())

    log_action(user["username"], "read_message", f"id={msg_id}")


def delete_message(user):
    msg_id = input("Введіть ID повідомлення для видалення: ").strip()
    if not msg_id:
        return

    path = find_message_file(msg_id)
    if not path:
        print("Повідомлення не знайдено.")
        return

    os.remove(path)
    # оновлюємо індекс
    with open(MESSAGES_INDEX, "r", encoding="utf-8") as f:
        lines = f.readlines()
    with open(MESSAGES_INDEX, "w", encoding="utf-8") as f:
        for line in lines:
            if not line.startswith(f"{msg_id}|"):
                f.write(line)
    log_action(user["username"], "delete_message", f"id={msg_id}")
    print(f"Повідомлення {msg_id} видалено.")

def next_message_id():
    if not os.path.exists(MESSAGES_INDEX):
        return 1
    with open(MESSAGES_INDEX, "r", encoding="utf-8") as f:
        ids = [int(line.split("|")[0]) for line in f if line.strip()]
    return max(ids, default=0) + 1


from utils import MESSAGES_DIR

def find_message_file(msg_id):
    """Повертає повний шлях до файлу повідомлення за його ID"""
    if not os.path.exists(MESSAGES_INDEX):
        return None
    with open(MESSAGES_INDEX, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("|")
            if parts[0] == msg_id:
                filename = parts[2]
                full_path = os.path.join(MESSAGES_DIR, filename)
                if os.path.exists(full_path):
                    return full_path
    return None

