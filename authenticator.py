import os
import math
import secrets
import time
from utils import T_SECONDS, FILES_DIR, ASK_FILE
from logger import log_action


def compute_Y(a, x):
    try:
        return math.floor(math.log10(a * x))
    except ValueError:
        return 0


def load_questions_for(username):
    """Повертає список (question, answer) із персонального або загального файлу."""
    user_file = os.path.join(FILES_DIR, f"ask_{username}.txt")
    path = user_file if os.path.exists(user_file) else ASK_FILE
    qa = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if "|" in line:
                q, a = line.strip().split("|", 1)
                qa.append((q.strip(), a.strip()))
    return qa


class Session:
    def __init__(self, user):
        self.user = user
        self.active = True
        self.last_check = time.time()

    def check_periodic(self, T=T_SECONDS):
        # якщо час перевірки ще не настав — нічого не робимо
        if time.time() - self.last_check < T:
            return

        # час перевірки настав — оновлюємо лічильник
        self.last_check = time.time()

        print("\nЧас для періодичної перевірки автентичності!")

        # Випадковий вибір типу перевірки
        if secrets.choice([True, False]):
            # --- Рукостискання ---
            x = secrets.randbelow(1000) + 1
            y_exp = compute_Y(self.user["a"], x)
            print(f"\nВиклик 'рукостискання': X = {x}")
            try:
                y_in = int(input("Введіть Y = floor(log10(a*X)): "))
            except ValueError:
                y_in = -1

            if y_in != y_exp:
                print("Неправильне 'рукостискання' — доступ скасовано.")
                log_action(self.user["username"], "handshake_fail", f"X={x}")
                self.active = False
            else:
                print("'Рукостискання' пройдено успішно.")
                log_action(self.user["username"], "handshake_ok", f"X={x}")

        else:
            # --- Контрольне питання ---
            q, a = secrets.choice(load_questions_for(self.user["username"]))
            ans = input(f"\nКонтрольне питання: {q}\nВаша відповідь: ").strip()
            if ans.lower() != a.lower():
                print("Неправильна відповідь — сеанс завершено.")
                log_action(self.user["username"], "question_fail", q)
                self.active = False
            else:
                print("Правильна відповідь.")
                log_action(self.user["username"], "question_ok", q)

    def stop(self):
        self.active = False
