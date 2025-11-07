import os
from utils import CATALOGS_DIR, permissions_marks
from logger import log_action

current_catalog = None


def handle_catalog_menu(user):
    """Головне меню роботи з каталогами"""
    global current_catalog

    perms = permissions_marks(user)

    while True:
        print("\n=== Робота з каталогами ===")
        print(f"Обрано каталог: {current_catalog if current_catalog else '-'}")

        print("1. Переглянути каталоги (+)")
        print("2. Обрати каталог (+)")
        print(f"3. Створити файл ({'+' if perms['create_file'] else '-'})")
        print(f"4. Прочитати файл ({'+' if perms['read_file'] else '-'})")
        print(f"5. Редагувати файл ({'+' if perms['edit_file'] else '-'})")
        print("6. Назад у головне меню")

        choice = input("\nОберіть дію: ").strip()

        if choice == "1":
            list_catalogs(user)

        elif choice == "2":
            current_catalog = choose_catalog(user)
            if current_catalog:
                log_action(user["username"], "choose_catalog", f"{current_catalog}")

        elif choice == "3":
            if not current_catalog:
                print("Спочатку оберіть каталог.")
            else:
                create_file(user)

        elif choice == "4":
            if not current_catalog:
                print("Каталог не обрано.")
            else:
                read_file(user)

        elif choice == "5":
            if not current_catalog:
                print("Каталог не обрано.")
            else:
                edit_file(user)

        elif choice == "6":
            log_action(user["username"], "exit_catalog_menu", "ok")
            return

        else:
            print("Невірний вибір.")


def list_catalogs(user):
    """Вивести лише ті каталоги, до яких користувач має доступ"""
    if not os.path.exists(CATALOGS_DIR):
        os.makedirs(CATALOGS_DIR)

    catalogs = os.listdir(CATALOGS_DIR)
    allowed = user.get("catalogs", [])
    visible_catalogs = [c for c in catalogs if c in allowed]

    if not visible_catalogs:
        print("У вас немає доступу до жодного каталогу.")
    else:
        print("\nДоступні каталоги:")
        for i, c in enumerate(visible_catalogs, start=1):
            print(f"{i}. {c}")
    log_action(user["username"], "list_catalogs", f"{len(visible_catalogs)} available")



def choose_catalog(user):
    """Дати змогу користувачу обрати каталог, враховуючи його права доступу"""
    catalogs = os.listdir(CATALOGS_DIR)
    if not catalogs:
        print("Каталогів немає.")
        return None

    # Якщо користувач має персональний список доступних каталогів
    allowed = user.get("catalogs", [])
    if not allowed:
        print("У вас немає доступу до жодного каталогу.")
        log_action(user["username"], "choose_catalog", "no access")
        return None

    # Фільтруємо каталоги, до яких користувач має доступ
    visible_catalogs = [c for c in catalogs if c in allowed]

    if not visible_catalogs:
        print("У вас немає доступу до наявних каталогів.")
        return None

    print("\nОберіть каталог (доступні лише ті, до яких є права):")
    for i, c in enumerate(visible_catalogs, start=1):
        print(f"{i}. {c}")

    try:
        index = int(input("→ Введіть номер: ")) - 1
        if 0 <= index < len(visible_catalogs):
            chosen_catalog = visible_catalogs[index]
            print(f"Обрано каталог: {chosen_catalog}")
            return chosen_catalog
        else:
            print("Неправильний номер.")
            return None
    except ValueError:
        print("Введіть число.")
        return None



def create_file(user):
    """Створення нового файлу"""
    filename = input("Введіть назву нового файлу: ").strip()
    if not filename:
        print("Назва файлу не може бути порожньою.")
        return

    file_path = os.path.join(CATALOGS_DIR, current_catalog, filename + ".txt")
    if os.path.exists(file_path):
        print("Файл уже існує.")
        return

    with open(file_path, "w", encoding="utf-8") as f:
        f.write("")  # порожній файл
    print(f"Файл '{filename}.txt' створено.")
    log_action(user["username"], "create_file", filename)


def read_file(user):
    """Читання вмісту файлу"""
    catalog_path = os.path.join(CATALOGS_DIR, current_catalog)
    files = [f for f in os.listdir(catalog_path) if f.endswith(".txt")]
    if not files:
        print("У каталозі немає файлів.")
        return

    print("\nДоступні файли:")
    for i, f in enumerate(files, start=1):
        print(f"{i}. {f}")

    try:
        index = int(input("→ Введіть номер файлу: ")) - 1
        if 0 <= index < len(files):
            file_path = os.path.join(catalog_path, files[index])
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            print("\nВміст файлу:")
            print("-" * 30)
            print(content if content else "(порожній)")
            print("-" * 30)
            log_action(user["username"], "read_file", f"success: {files[index]}")
        else:
            print("Невірний номер.")
    except ValueError:
        print("Введіть число.")


def edit_file(user):
    """Редагування файлу"""
    catalog_path = os.path.join(CATALOGS_DIR, current_catalog)
    files = [f for f in os.listdir(catalog_path) if f.endswith(".txt")]
    if not files:
        print("Немає файлів для редагування.")
        log_action(user["username"], "edit_file", "no files")
        return

    print("\nФайли для редагування:")
    for i, f in enumerate(files, start=1):
        print(f"{i}. {f}")

    try:
        index = int(input("→ Введіть номер файлу: ")) - 1
        if 0 <= index < len(files):
            file_path = os.path.join(catalog_path, files[index])
            print("Введіть новий текст (залиште порожнім для скасування):")
            new_text = input("> ")
            if new_text.strip() == "":
                print("Редагування скасовано.")
                return
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(new_text)
            print("Файл оновлено.")
            log_action(user["username"], "edit_file", f"success: {files[index]}")
        else:
            print("Невірний номер.")
    except ValueError:
        print("Введіть число.")
