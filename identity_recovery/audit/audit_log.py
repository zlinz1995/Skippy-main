from __future__ import annotations

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
HISTORY_FILE = PROJECT_ROOT / "recovery_history.json"


def load_history():
    if not HISTORY_FILE.exists():
        return {}
    with HISTORY_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_history(history):
    with HISTORY_FILE.open("w", encoding="utf-8") as f:
        json.dump(history, f, indent=4)

__all__ = ["HISTORY_FILE", "load_history", "save_history"]
