import json
import os

# 故意保留硬编码目录，给 refactor agent 识别
DEFAULT_SAVE_DIR = "temp_projects"


def ensure_save_dir():
    if not os.path.exists(DEFAULT_SAVE_DIR):
        os.makedirs(DEFAULT_SAVE_DIR)


def load_project(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_project(data, filename):
    ensure_save_dir()
    path = os.path.join(DEFAULT_SAVE_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return path
