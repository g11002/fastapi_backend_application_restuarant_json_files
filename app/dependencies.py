import json
import os
from pathlib import Path

# Base path to JSON files
JSON_DIR = Path(__file__).resolve().parent.parent / "jsonfiles"


def _load_json(filename: str) -> list[dict]:
    """Load a JSON file from the jsonfiles directory."""
    filepath = JSON_DIR / filename
    with open(filepath, "r") as f:
        return json.load(f)


def _save_json(filename: str, data: list[dict]) -> None:
    """Save data back to a JSON file."""
    filepath = JSON_DIR / filename
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def _get_next_id(data: list[dict]) -> int:
    """Get the next available ID for a list of records."""
    if not data:
        return 1
    return max(item["id"] for item in data) + 1


# ──────────────────────── Dependency Functions ──────────────────

def get_restaurants() -> list[dict]:
    return _load_json("restaurants.json")


def save_restaurants(data: list[dict]) -> None:
    _save_json("restaurants.json", data)


def get_categories() -> list[dict]:
    return _load_json("categories.json")


def save_categories(data: list[dict]) -> None:
    _save_json("categories.json", data)


def get_menus() -> list[dict]:
    return _load_json("menus.json")


def save_menus(data: list[dict]) -> None:
    _save_json("menus.json", data)


def get_customers() -> list[dict]:
    return _load_json("customers.json")


def save_customers(data: list[dict]) -> None:
    _save_json("customers.json", data)


def get_orders() -> list[dict]:
    return _load_json("orders.json")


def save_orders(data: list[dict]) -> None:
    _save_json("orders.json", data)


def get_reviews() -> list[dict]:
    return _load_json("reviews.json")


def save_reviews(data: list[dict]) -> None:
    _save_json("reviews.json", data)


def get_next_id(data: list[dict]) -> int:
    return _get_next_id(data)
