import random
import os
from utils import INPUT_TXT, CLOSE_TXT, OUT_TXT

def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def egcd(a, b):
    if a == 0:
        return b, 0, 1
    g, y, x = egcd(b % a, a)
    return g, x - (b // a) * y, y


def modinv(a, m):
    """Обчислює обернене число до a за модулем m"""
    g, x, y = egcd(a, m)
    if g != 1:
        raise ValueError("Немає оберненого елемента")
    return x % m


def is_prime(n, k=5):
    """Тест Міллера–Рабіна для перевірки простоти"""
    if n < 2:
        return False
    for p in [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]:
        if n % p == 0:
            return n == p
    # записуємо n-1 як 2^r * d
    r, d = 0, n - 1
    while d % 2 == 0:
        d //= 2
        r += 1
    for _ in range(k):
        a = random.randrange(2, n - 2)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


def gen_prime(digits):
    """Генерує просте число з певною кількістю цифр"""
    while True:
        n = random.randrange(10**(digits - 1), 10**digits)
        if is_prime(n):
            return n


def gen_rsa_keys(R, private_path="private.pem", public_path="public.pem"):
    """
    Генерує ключі RSA довжиною R десяткових цифр.
    Зберігає відкритий і закритий ключі у текстових файлах.
    """
    # приблизно половина цифр для p і q
    half = R // 2
    p = gen_prime(half)
    q = gen_prime(half)
    while q == p:
        q = gen_prime(half)

    n = p * q
    phi = (p - 1) * (q - 1)

    # вибираємо e
    e = 65537
    if gcd(e, phi) != 1:
        e = 3
        while gcd(e, phi) != 1:
            e += 2

    # шукаємо d
    d = modinv(e, phi)

    # зберігаємо ключі
    with open(public_path, "w") as f:
        f.write(f"{n}\n{e}\n")
    with open(private_path, "w") as f:
        f.write(f"{n}\n{d}\n")

    print(f"RSA ключі згенеровано (n має {len(str(n))} цифр)")
    return n, e, d


def load_key(path):
    with open(path, "r") as f:
        lines = f.read().strip().splitlines()
    return int(lines[0]), int(lines[1])


def rsa_encrypt_file(public_path, in_path=INPUT_TXT, out_path=CLOSE_TXT):
    """Поблочне шифрування з записом довжини блока для коректного відновлення."""
    n, e = load_key(public_path)

    with open(in_path, "rb") as f:
        data = f.read()

    # number of bytes that fit safely so that m < n
    block_size = max(1, (n.bit_length() - 1) // 8)

    encrypted_parts = []
    for i in range(0, len(data), block_size):
        block = data[i:i+block_size]                # bytes
        m = int.from_bytes(block, byteorder="big")  # integer < n
        c = pow(m, e, n)
        # зберігаємо довжину блока і саме число шифротексту
        # формат: <len>:<c>
        encrypted_parts.append(f"{len(block)}:{c}")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(" ".join(encrypted_parts))

    print(f"Повідомлення зашифровано → {out_path} (block_size={block_size} bytes)")



def rsa_decrypt_file(private_path, in_path=CLOSE_TXT, out_path=OUT_TXT):
    """Поблочне розшифрування, читає довжину кожного блока і точно відновлює байти."""
    n, d = load_key(private_path)

    if not os.path.exists(in_path):
        raise FileNotFoundError(in_path)

    with open(in_path, "r", encoding="utf-8") as f:
        content = f.read().strip()
    if not content:
        # порожній файл
        with open(out_path, "wb") as fout:
            fout.write(b"")
        print(f"Порожній {out_path}")
        return

    parts = content.split()
    out_bytes = bytearray()
    for part in parts:
        # part формат: "<length>:<c>"
        if ":" not in part:
            c = int(part)
            assumed_len = max(1, (n.bit_length() - 1) // 8)
            m = pow(c, d, n)
            block_bytes = m.to_bytes(assumed_len, byteorder="big").lstrip(b"\x00")
            out_bytes += block_bytes
        else:
            blen_str, c_str = part.split(":", 1)
            blen = int(blen_str)
            c = int(c_str)
            m = pow(c, d, n)
            # точно відновлюємо blen байтів (включаючи провідні нулі)
            block_bytes = m.to_bytes(blen, byteorder="big")
            out_bytes += block_bytes

    # записуємо результат як бінарний (щоб правильно зберегти будь-які байти)
    with open(out_path, "wb") as fout:
        fout.write(out_bytes)

    print(f"Повідомлення розшифровано → {out_path}")
