import json
import os


PROGRESS_FILE = "progress.json"


def load_all_progress():
    if not os.path.exists(PROGRESS_FILE):
        return {}

    try:
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_all_progress(data):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_progress(username):
    data = load_all_progress()
    user_data = data.get(username, {})
    completed = user_data.get("completed_lessons", [])
    return set(completed)


def save_progress(username, completed_lessons):
    data = load_all_progress()
    data[username] = {
        "completed_lessons": sorted(list(completed_lessons))
    }
    save_all_progress(data)