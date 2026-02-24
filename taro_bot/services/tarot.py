import random

MAJOR_ARCANA = [
    "The Fool", "The Magician", "The High Priestess", "The Empress", "The Emperor",
    "The Hierophant", "The Lovers", "The Chariot", "Strength", "The Hermit",
    "Wheel of Fortune", "Justice", "The Hanged Man", "Death", "Temperance",
    "The Devil", "The Tower", "The Star", "The Moon", "The Sun",
    "Judgement", "The World"
]

MINOR_ARCANA = []
suits = ["Wands", "Cups", "Swords", "Pentacles"]
ranks = ["Ace", "Two", "Three", "Four", "Five", "Six", "Seven",
         "Eight", "Nine", "Ten", "Page", "Knight", "Queen", "King"]
for suit in suits:
    for rank in ranks:
        MINOR_ARCANA.append(f"{rank} of {suit}")

FULL_DECK = MAJOR_ARCANA + MINOR_ARCANA

SPREADS = {
    "one_card": {
        "name": "Карта дня",
        "emoji": "🃏",
        "positions": ["Послание дня"],
        "count": 1,
        "description": "Одна карта — главный совет или энергия момента"
    },
    "three_card": {
        "name": "Прошлое · Настоящее · Будущее",
        "emoji": "🌙✨🔮",
        "positions": ["Прошлое", "Настоящее", "Будущее"],
        "count": 3,
        "description": "Три карты раскрывают линию времени твоей ситуации"
    },
    "celtic_cross": {
        "name": "Кельтский крест",
        "emoji": "✝️",
        "positions": [
            "Текущая ситуация", "Что мешает / помогает", "Основа ситуации",
            "Прошлое", "Возможное будущее", "Ближайшее будущее",
            "Ты сам", "Окружение", "Надежды и страхи", "Итог"
        ],
        "count": 10,
        "description": "Глубокий расклад на 10 карт — полная карта ситуации"
    },
    "relationship": {
        "name": "Отношения",
        "emoji": "💕",
        "positions": ["Ты", "Партнёр", "Связь между вами", "Что мешает", "Совет"],
        "count": 5,
        "description": "Расклад на отношения — любовь, дружба, партнёрство"
    },
    "year_ahead": {
        "name": "Год вперёд",
        "emoji": "🗓️",
        "positions": ["Янв", "Фев", "Мар", "Апр", "Май", "Июн",
                      "Июл", "Авг", "Сен", "Окт", "Ноя", "Дек", "Итог года"],
        "count": 13,
        "description": "13 карт — по одной на каждый месяц и общая энергия года"
    }
}


def draw_spread(spread_type: str) -> dict:
    """Draw cards for a given spread type."""
    spread = SPREADS.get(spread_type, SPREADS["one_card"])
    deck = FULL_DECK.copy()
    random.shuffle(deck)

    cards = []
    for i, position in enumerate(spread["positions"]):
        card = deck[i]
        is_reversed = random.random() < 0.3  # 30% chance reversed
        cards.append({
            "position": position,
            "card": card,
            "reversed": is_reversed
        })

    return {
        "spread_type": spread_type,
        "spread_name": spread["name"],
        "cards": cards
    }


def calculate_life_path(birth_date: str) -> int:
    """Calculate numerology life path number from DD.MM.YYYY."""
    try:
        digits = [int(d) for d in birth_date.replace(".", "").replace("-", "").replace("/", "")]
        total = sum(digits)
        while total > 9 and total not in (11, 22, 33):
            total = sum(int(d) for d in str(total))
        return total
    except Exception:
        return 0


def get_zodiac(birth_date: str) -> str:
    """Get zodiac sign from DD.MM.YYYY."""
    try:
        # Normalize separators
        normalized = birth_date.replace("-", ".").replace("/", ".")
        parts = normalized.split(".")
        if len(parts) < 2:
            return "неизвестно"
        day = int(parts[0])
        month = int(parts[1])
        if month < 1 or month > 12 or day < 1 or day > 31:
            return "неизвестно"
        zodiacs = [
            (1, 20, "Козерог"), (2, 19, "Водолей"), (3, 20, "Рыбы"),
            (4, 20, "Овен"), (5, 21, "Телец"), (6, 21, "Близнецы"),
            (7, 23, "Рак"), (8, 23, "Лев"), (9, 23, "Дева"),
            (10, 23, "Весы"), (11, 22, "Скорпион"), (12, 22, "Стрелец"),
            (12, 31, "Козерог")
        ]
        for m, d, sign in zodiacs:
            if month < m or (month == m and day <= d):
                return sign
        return "Козерог"
    except Exception:
        return "неизвестно"
