from identification import check_login
from utils import ensure_files, permissions_marks
import file_manager
import message_manager
import registry
from authenticator import Session


import time
import sys

def main_menu(user):
    """Головна панель управління — показує пункти залежно від рівня користувача"""
    perms = permissions_marks(user)
    session = Session(user)

    while True:
        if not session.active:
            print("Сесію завершено через невдалу автентифікацію.")
            break

        print("\n=== Головне меню HeavenlySecure ===")
        print(f"Ви увійшли як: {user['username']} | Рівень доступу: {user['level']}")
        print("-" * 40)

        print("1. Робота з каталогами")
        print("2. RSA повідомлення")

        if perms["manage_users"]:
            print("3. Керування користувачами")
            print("4. Вихід")
        else:
            print("3. Вихід")

        choice = input("\nОберіть дію: ").strip()


        if choice == "1":
            file_manager.handle_catalog_menu(user)

        elif choice == "2":
            message_manager.handle_rsa_menu(user)

        elif choice == "3" and perms["manage_users"]:
            registry.handle_user_management(user)

        elif (choice == "3" and not perms["manage_users"]) or (choice == "4" and perms["manage_users"]):
            print("Вихід із системи...")
            time.sleep(1)
            sys.exit()

        else:
            print("Невірний вибір, спробуйте ще раз.")
        session.check_periodic()

def login_screen():
    """Простий екран логіну"""
    print("=== Система ідентифікації та автентифікації ===")
    username = input("Логін: ").strip()
    password = input("Пароль: ").strip()
    return check_login(username, password)


def main():
    ensure_files()

    # Етап автентифікації
    user = None
    while user is None:
        user = login_screen()
        if not user:
            print("Невірний логін або пароль. Спробуйте ще раз.\n")

    print(f"\nВітаємо, {user['username']}! Вхід успішний.\n")





    # Головне меню
    main_menu(user)


if __name__ == "__main__":
    main()
