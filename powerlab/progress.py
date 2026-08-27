"""Small, portable JSON progress store."""

from __future__ import annotations

import json
import os
from pathlib import Path

from PySide6.QtCore import QObject, Signal

from powerlab.curriculum import LAB_ORDER


def default_progress() -> dict:
    return {"version": 3, "cadet_name": "Commander", "completed": {lab: [] for lab in LAB_ORDER}}


def default_progress_path() -> Path:
    override = os.environ.get("PYTHON_POWER_LAB_PROGRESS")
    if override:
        return Path(override)
    base = Path(os.environ.get("LOCALAPPDATA", Path.home()))
    return base / "PythonPowerLab" / "progress.json"


class ProgressStore(QObject):
    changed = Signal()

    def __init__(self, path: Path | None = None) -> None:
        super().__init__()
        self.path = path or default_progress_path()
        self.data = self.load()

    def load(self) -> dict:
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
            base = default_progress()
            base["cadet_name"] = str(loaded.get("cadet_name", "Commander"))[:30]
            for lab in LAB_ORDER:
                values = loaded.get("completed", {}).get(lab, [])
                base["completed"][lab] = sorted({int(v) for v in values if 1 <= int(v) <= 24})
            return base
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return default_progress()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        temporary.replace(self.path)

    def complete(self, lab: str, level: int) -> bool:
        completed = self.data["completed"][lab]
        if level in completed:
            return False
        completed.append(level)
        completed.sort()
        self.save()
        self.changed.emit()
        return True

    def reset(self) -> None:
        self.data = default_progress()
        self.save()
        self.changed.emit()
