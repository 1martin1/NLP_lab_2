def calculate_weight(gear_list: list) -> dict:
    weights = {
        "палатка": 2500,
        "спальник": 1200,
        "коврик": 600,
        "котелок": 400,
        "горелка": 300,
        "вода": 2000,
        "еда": 1500,
        "куртка": 700,
        "аптечка": 300,
        "фонарик": 150
    }

    total_weight = 0
    details = {}

    for item in gear_list:
        key = item.lower()
        item_weight = weights.get(key, 500)  # если неизвестно — 500 г
        details[item] = item_weight
        total_weight += item_weight

    return {
        "total_weight_grams": total_weight,
        "details": details
    }
