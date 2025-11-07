from utils import MAX_USERS, LEVELS, A_GLOBAL, NAMEUSER
from logger import log_action
import os

def read_users():
    """Зчитує всіх користувачів із nameuser.txt"""
    users = []
    if not os.path.exists(NAMEUSER):
        return users
    with open(NAMEUSER, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split("|")
            if len(parts) >= 5:
                catalogs = parts[4].split(",") if parts[4] else []
            else:
                catalogs = []
            users.append({
                "username": parts[0],
                "password": parts[1],
                "level": int(parts[2]),
                "a": int(float(parts[3])),
                "catalogs": catalogs
            })
    return users


def write_users(users):
    """Перезаписує nameuser.txt з оновленими даними."""
    with open(NAMEUSER, "w", encoding="utf-8") as f:
        for u in users:
            f.write(f"{u['username']}|{u['password']}|{u['level']}|{u['a']}|{','.join(u['catalogs'])}\n")


def list_users():
    users = read_users()
    if not users:
        print("Користувачів немає.")
    else:
        print("\nСписок користувачів:")
        for i, u in enumerate(users, 1):
            print(f"{i}. {u['username']} (рівень {u['level']})")
    return users


def add_user(username, password, level):
    users = read_users()
    if any(u["username"] == username for u in users):
        print("Користувач вже існує.")
        return False
    if len(users) >= MAX_USERS:
        print("Досягнуто максимум користувачів.")
        return False

    users.append({
        "username": username,
        "password": password,
        "level": level,
        "a": A_GLOBAL,
        "catalogs": []
    })

    write_users(users)
    print("Користувача додано.")
    return True



def remove_user(username):
    users = read_users()
    new_users = [u for u in users if u["username"] != username]
    if len(new_users) == len(users):
        print(" Користувача не знайдено.")
        return False
    write_users(new_users)
    print("Користувача видалено.")
    return True


def edit_user(username):
    users = read_users()
    for u in users:
        if u["username"] == username:
            print(f"Редагування користувача {username}:")
            new_pass = input("Новий пароль (Enter — без змін): ").strip()
            new_level = input("Новий рівень (1-3, Enter — без змін): ").strip()

            if new_pass:
                u["password"] = new_pass
            if new_level:
                try:
                    u["level"] = int(new_level)
                except ValueError:
                    print("Некоректне значення рівня.")
            write_users(users)
            print("Дані користувача оновлено.")
            return True
    print(" Користувача не знайдено.")
    return False


def handle_user_management(current_user):
    """Меню для адміністратора"""
    while True:
        print("\n=== Керування користувачами ===")
        print("1. Переглянути користувачів")
        print("2. Додати користувача")
        print("3. Видалити користувача")
        print("4. Редагувати користувача")
        print("5. Редагувати доступ до каталогів користувача")
        print("6. Назад")

        choice = input("Оберіть дію: ").strip()

        if choice == "1":
            list_users()
            log_action(current_user["username"], "list_users", "ok")

        elif choice == "2":
            username = input("Ім'я користувача: ").strip()
            password = input("Пароль: ").strip()
            try:
                level = int(input("Рівень (1-3): "))
                success = add_user(username, password, level)
                status = "success" if success else "fail"
                log_action(current_user["username"], "add_user", f"{username}|{status}")
            except ValueError:
                print("Рівень має бути числом.")

        elif choice == "3":
            username = input("Введіть ім'я користувача для видалення: ").strip()
            success = remove_user(username)
            status = "success" if success else "fail"
            log_action(current_user["username"], "remove_user", f"{username}|{status}")

        elif choice == "4":
            username = input("Ім'я користувача для редагування: ").strip()
            success = edit_user(username)
            status = "success" if success else "fail"
            log_action(current_user["username"], "edit_user", f"{username}|{status}")

        elif choice == "5":
            username = input("Введіть логін користувача для редагування каталогів: ")
            edit_user_catalogs(current_user, username)

        elif choice == "6":
            return
        else:
            print("Невірний вибір.")

def edit_user_catalogs(editor_user, username):
    users = read_users()
    user = next((u for u in users if u['username'] == username), None)
    if not user:
        print("Користувача не знайдено.")
        log_action(editor_user["username"], "edit_user_catalogs", f"{username}|fail:not found")
        return

    catalogs_all = ["A", "B", "C", "D", "E"]

    while True:
        print("\n=== Керування доступом до каталогів ===")
        for i, c in enumerate(catalogs_all, start=1):
            mark = "✓" if c in user["catalogs"] else "✗"
            print(f"{i}. {c} [{mark}]")

        choice = input("\nВведіть номер каталогу для зміни доступу (або 0 для виходу): ").strip()
        if choice == "0":
            break
        if not choice.isdigit() or not (1 <= int(choice) <= len(catalogs_all)):
            print("Некоректний вибір.")
            continue

        catalog = catalogs_all[int(choice) - 1]
        if catalog in user["catalogs"]:
            user["catalogs"].remove(catalog)
            print(f"Доступ до каталогу {catalog} видалено.")
        else:
            user["catalogs"].append(catalog)
            print(f"Доступ до каталогу {catalog} надано.")

    # оновлюємо у файлі
    write_users(users)
    print("Зміни збережено.")
    log_action(editor_user["username"], "edit_user_catalogs", f"{username}|updated")

