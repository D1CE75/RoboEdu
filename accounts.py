import json
import os
import pyotp

USERS_FILE = "users.json"


def save_users_data(data):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def normalize_users_data(data):
    # Вариант 1: пусто
    if not data:
        return []

    # Вариант 2: если это словарь вида {"users": [...]}
    if isinstance(data, dict):
        if "users" in data and isinstance(data["users"], list):
            data = data["users"]
        else:
            return []

    # Вариант 3: если это список строк ["Dias", "Alex"]
    if isinstance(data, list) and len(data) > 0 and isinstance(data[0], str):
        new_data = []
        for username in data:
            new_data.append({
                "username": username,
                "otp_secret": pyotp.random_base32(),
            })
        save_users_data(new_data)
        return new_data

    # Вариант 4: если это уже список словарей
    if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
        changed = False
        normalized = []

        for user in data:
            if "username" not in user:
                continue

            if "otp_secret" not in user or not user["otp_secret"]:
                user["otp_secret"] = pyotp.random_base32()
                changed = True

            normalized.append({
                "username": user["username"],
                "otp_secret": user["otp_secret"],
            })

        if changed:
            save_users_data(normalized)

        return normalized

    return []


def load_users_data():
    if not os.path.exists(USERS_FILE):
        return []

    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return []

    return normalize_users_data(data)


def load_users():
    return [user["username"] for user in load_users_data()]


def find_user(username):
    for user in load_users_data():
        if user["username"] == username:
            return user
    return None


def add_user(username):
    username = username.strip()

    if not username:
        return False, "Введите имя пользователя."

    data = load_users_data()

    for user in data:
        if user["username"].lower() == username.lower():
            return False, "Такой пользователь уже существует."

    new_user = {
        "username": username,
        "otp_secret": pyotp.random_base32(),
    }

    data.append(new_user)
    save_users_data(data)

    return True, "Пользователь создан."