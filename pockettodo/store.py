import json
import os
import re
from datetime import date
from pathlib import Path


def data_path() -> Path:
    override = os.environ.get("POCKETTODO_FILE")
    return Path(override) if override else Path.home() / ".pockettodo.json"


def load() -> list[dict]:
    path = data_path()
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def save(items: list[dict]) -> None:
    data_path().write_text(json.dumps(items, indent=2), encoding="utf-8")


def add(title: str, due: str | None = None) -> dict:
    if due is not None:
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", due):
            raise ValueError("invalid date format")
        try:
            date.fromisoformat(due)
        except ValueError:
            raise ValueError("invalid date format")
    items = load()
    item = {"id": max((i["id"] for i in items), default=0) + 1, "title": title, "done": False, "due": due}
    items.append(item)
    save(items)
    return item


def complete(item_id: int) -> dict:
    items = load()
    for item in items:
        if item["id"] == item_id:
            item["done"] = True
            save(items)
            return item
    raise KeyError(item_id)


def is_overdue(item: dict, today: date | None = None) -> bool:
    if item.get("done", False):
        return False
    due = item.get("due")
    if not due:
        return False
    if today is None:
        today = date.today()
    try:
        due_date = date.fromisoformat(due)
    except ValueError:
        return False
    return due_date < today
