import json
import os

MODULE_PROGRESS_FILE = "module_progress.json"

DEFAULT_MODULE_PROGRESS = {
    "basics": {"completed": 0, "total": 5},
    "sensors": {"completed": 0, "total": 5},
    "navigation": {"completed": 0, "total": 3},
    "line": {"completed": 0, "total": 3},
    "slam": {"completed": 0, "total": 1},
    "vacuum": {"completed": 0, "total": 1},
}


def load_all_module_progress():
    if not os.path.exists(MODULE_PROGRESS_FILE):
        return {}

    try:
        with open(MODULE_PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_all_module_progress(data):
    with open(MODULE_PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_module_progress(username):
    data = load_all_module_progress()

    if username not in data:
        data[username] = DEFAULT_MODULE_PROGRESS.copy()
        save_all_module_progress(data)

    user_progress = data[username]

    for module_name, defaults in DEFAULT_MODULE_PROGRESS.items():
        if module_name not in user_progress:
            user_progress[module_name] = defaults.copy()

    save_all_module_progress(data)
    return user_progress


def save_module_progress(username, progress):
    data = load_all_module_progress()
    data[username] = progress
    save_all_module_progress(data)


def update_module_progress(username, module_name, completed, total):
    data = load_all_module_progress()

    if username not in data:
        data[username] = DEFAULT_MODULE_PROGRESS.copy()

    data[username][module_name] = {
        "completed": completed,
        "total": total,
    }

    save_all_module_progress(data)


def get_module_status(progress_item):
    completed = progress_item.get("completed", 0)
    total = progress_item.get("total", 1)

    if completed <= 0:
        return "Не начат"
    if completed < total:
        return "В процессе"
    return "Пройден"