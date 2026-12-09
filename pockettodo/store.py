import csv
import io
import json
import os
from pathlib import Path

def export_csv() -> str:
    items = load()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "title", "done"])
    for item in items:
        writer.writerow([item["id"], item["title"], item["done"]])
    return output.getvalue()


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


def add(title: str) -> dict:
    items = load()
    item = {"id": max((i["id"] for i in items), default=0) + 1, "title": title, "done": False}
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
