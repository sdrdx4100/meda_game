"""JSON based save/load for GameData."""

import json
import os

from src.core.constants import SAVE_DIR, SAVE_FILE
from src.core.game_data import GameData


def _save_path() -> str:
    return os.path.join(SAVE_DIR, SAVE_FILE)


def has_save() -> bool:
    return os.path.isfile(_save_path())


def save_game(game_data: GameData) -> None:
    os.makedirs(SAVE_DIR, exist_ok=True)
    with open(_save_path(), "w", encoding="utf-8") as f:
        json.dump(game_data.to_dict(), f, ensure_ascii=False, indent=2)


def load_game() -> GameData | None:
    path = _save_path()
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return GameData.from_dict(data)
    except (json.JSONDecodeError, KeyError, OSError):
        return None


def delete_save() -> None:
    path = _save_path()
    if os.path.isfile(path):
        os.remove(path)
