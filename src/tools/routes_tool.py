import json
from pathlib import Path


DATA_PATH = Path("../data/routes.json")


def get_route_info(route_name: str) -> dict | None:
    if not DATA_PATH.exists():
        print("None")
        return None

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        routes = json.load(f)

    key = route_name.lower()
    return routes.get(key)
