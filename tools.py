"""
Модуль инструментов (Tools) для планирования путешествий.

Каждый инструмент — это функция, возвращающая симулированные данные.
В реальном проекте они обращались бы к API (Aviasales, Booking, OpenWeather и т.д.).
Инструменты используются как в жёстком воркфлоу, так и автономным агентом.
"""

import random
from langchain_core.tools import tool


# ---------------------------------------------------------------------------
# Данные-заглушки (mock data)
# ---------------------------------------------------------------------------

WEATHER_DATA = {
    "париж": {"temp": 14, "condition": "Облачно, временами дождь", "rain": True},
    "рим": {"temp": 22, "condition": "Солнечно и тепло", "rain": False},
    "токио": {"temp": 18, "condition": "Переменная облачность", "rain": False},
    "лондон": {"temp": 10, "condition": "Дождь и туман", "rain": True},
    "барселона": {"temp": 25, "condition": "Ясно и жарко", "rain": False},
    "стамбул": {"temp": 20, "condition": "Солнечно", "rain": False},
    "нью-йорк": {"temp": 8, "condition": "Холодно, ветрено", "rain": False},
    "дубай": {"temp": 35, "condition": "Очень жарко, солнечно", "rain": False},
    "бангкок": {"temp": 32, "condition": "Жарко и влажно, возможен дождь", "rain": True},
    "москва": {"temp": -5, "condition": "Снег, холодно", "rain": False},
}

FLIGHTS_DATA = {
    "париж": [
        {"airline": "Air France", "price": 350, "duration": "3ч 45мин", "departure": "08:00"},
        {"airline": "Aeroflot", "price": 280, "duration": "4ч 10мин", "departure": "14:30"},
    ],
    "рим": [
        {"airline": "Alitalia", "price": 300, "duration": "3ч 30мин", "departure": "09:15"},
        {"airline": "S7 Airlines", "price": 250, "duration": "4ч 00мин", "departure": "17:00"},
    ],
    "токио": [
        {"airline": "Japan Airlines", "price": 800, "duration": "10ч 30мин", "departure": "23:00"},
        {"airline": "Aeroflot", "price": 650, "duration": "12ч 00мин", "departure": "11:00"},
    ],
    "лондон": [
        {"airline": "British Airways", "price": 320, "duration": "4ч 00мин", "departure": "07:30"},
        {"airline": "EasyJet", "price": 180, "duration": "4ч 30мин", "departure": "12:00"},
    ],
    "барселона": [
        {"airline": "Vueling", "price": 220, "duration": "4ч 20мин", "departure": "06:45"},
        {"airline": "Iberia", "price": 310, "duration": "3ч 50мин", "departure": "15:30"},
    ],
    "стамбул": [
        {"airline": "Turkish Airlines", "price": 200, "duration": "3ч 15мин", "departure": "10:00"},
        {"airline": "Pegasus", "price": 150, "duration": "3ч 40мин", "departure": "18:00"},
    ],
}

HOTELS_DATA = {
    "париж": [
        {"name": "Hôtel Le Marais", "stars": 4, "price_per_night": 150, "rating": 8.7},
        {"name": "Ibis Paris Centre", "stars": 3, "price_per_night": 90, "rating": 7.5},
    ],
    "рим": [
        {"name": "Hotel Roma Centro", "stars": 4, "price_per_night": 120, "rating": 8.9},
        {"name": "B&B Colosseo", "stars": 3, "price_per_night": 75, "rating": 8.2},
    ],
    "токио": [
        {"name": "Shinjuku Granbell", "stars": 4, "price_per_night": 180, "rating": 9.0},
        {"name": "Tokyo Capsule Inn", "stars": 2, "price_per_night": 40, "rating": 7.8},
    ],
    "лондон": [
        {"name": "The Tower Hotel", "stars": 4, "price_per_night": 200, "rating": 8.5},
        {"name": "Premier Inn London", "stars": 3, "price_per_night": 110, "rating": 7.9},
    ],
    "барселона": [
        {"name": "Hotel Barcelona 1882", "stars": 4, "price_per_night": 140, "rating": 9.1},
        {"name": "Generator Barcelona", "stars": 2, "price_per_night": 55, "rating": 7.6},
    ],
    "стамбул": [
        {"name": "Sultanahmet Palace", "stars": 4, "price_per_night": 100, "rating": 8.8},
        {"name": "Istanbul Budget Inn", "stars": 2, "price_per_night": 35, "rating": 7.3},
    ],
}

ATTRACTIONS_OUTDOOR = {
    "париж": ["Сад Тюильри", "Люксембургский сад", "Набережная Сены", "Монмартр"],
    "рим": ["Колизей", "Римский Форум", "Вилла Боргезе", "Фонтан Треви"],
    "токио": ["Парк Уэно", "Сад Хамарикю", "Храм Мэйдзи", "Гора Такао"],
    "лондон": ["Гайд-парк", "Тауэрский мост", "Кью-Гарденс", "Камден-маркет"],
    "барселона": ["Парк Гуэль", "Пляж Барселонета", "Гора Монжуик", "Рамбла"],
    "стамбул": ["Парк Гюльхане", "Босфор (прогулка на катере)", "Принцевы острова", "Пьер Лоти"],
}

ATTRACTIONS_INDOOR = {
    "париж": ["Лувр", "Музей Орсе", "Центр Помпиду", "Опера Гарнье"],
    "рим": ["Ватиканские музеи", "Галерея Боргезе", "Пантеон", "Капитолийские музеи"],
    "токио": ["Музей Гибли", "Национальный музей Токио", "Акихабара", "TeamLab Borderless"],
    "лондон": ["Британский музей", "Тейт Модерн", "Национальная галерея", "Музей Шерлока Холмса"],
    "барселона": ["Саграда Фамилия", "Музей Пикассо", "Дом Бальо", "Музей MACBA"],
    "стамбул": ["Айя-София", "Дворец Топкапы", "Базилика Цистерна", "Гранд-базар"],
}


# ---------------------------------------------------------------------------
# Инструменты (Tools) — декорированы @tool для LangChain
# ---------------------------------------------------------------------------

@tool
def search_weather(city: str) -> str:
    """Поиск текущей погоды в указанном городе. Принимает название города на русском языке."""
    city_lower = city.lower().strip()
    if city_lower in WEATHER_DATA:
        w = WEATHER_DATA[city_lower]
        rain_info = "⚠️ Ожидается дождь — рекомендуется взять зонт." if w["rain"] else "☀️ Дождя не ожидается."
        return (
            f"Погода в городе {city.title()}:\n"
            f"  Температура: {w['temp']}°C\n"
            f"  Условия: {w['condition']}\n"
            f"  {rain_info}"
        )
    return f"Данные о погоде для города «{city}» не найдены. Попробуйте: {', '.join(WEATHER_DATA.keys())}."


@tool
def search_flights(city: str) -> str:
    """Поиск авиабилетов в указанный город. Принимает название города на русском языке."""
    city_lower = city.lower().strip()
    if city_lower in FLIGHTS_DATA:
        flights = FLIGHTS_DATA[city_lower]
        lines = [f"Авиабилеты в {city.title()}:"]
        for f in flights:
            lines.append(
                f"  ✈️ {f['airline']} — ${f['price']}, "
                f"время в пути: {f['duration']}, вылет: {f['departure']}"
            )
        return "\n".join(lines)
    return f"Рейсы в город «{city}» не найдены. Доступные направления: {', '.join(FLIGHTS_DATA.keys())}."


@tool
def search_hotels(city: str) -> str:
    """Поиск отелей в указанном городе. Принимает название города на русском языке."""
    city_lower = city.lower().strip()
    if city_lower in HOTELS_DATA:
        hotels = HOTELS_DATA[city_lower]
        lines = [f"Отели в городе {city.title()}:"]
        for h in hotels:
            lines.append(
                f"  🏨 {h['name']} ({'⭐' * h['stars']}) — "
                f"${h['price_per_night']}/ночь, рейтинг: {h['rating']}/10"
            )
        return "\n".join(lines)
    return f"Отели в городе «{city}» не найдены. Доступные города: {', '.join(HOTELS_DATA.keys())}."


@tool
def search_attractions(city: str) -> str:
    """Поиск достопримечательностей в указанном городе. Возвращает как уличные, так и закрытые варианты.
    Принимает название города на русском языке."""
    city_lower = city.lower().strip()
    outdoor = ATTRACTIONS_OUTDOOR.get(city_lower, [])
    indoor = ATTRACTIONS_INDOOR.get(city_lower, [])
    if outdoor or indoor:
        lines = [f"Достопримечательности в городе {city.title()}:"]
        if outdoor:
            lines.append("  🌳 На открытом воздухе: " + ", ".join(outdoor))
        if indoor:
            lines.append("  🏛️ В помещении / крытые: " + ", ".join(indoor))
        return "\n".join(lines)
    return f"Достопримечательности в городе «{city}» не найдены. Доступные: {', '.join(ATTRACTIONS_OUTDOOR.keys())}."


@tool
def calculate_budget(flight_price: int, hotel_price_per_night: int, nights: int, daily_expenses: int = 50) -> str:
    """Калькулятор бюджета поездки. Считает общую стоимость на основе цены билетов,
    отеля, количества ночей и ежедневных расходов."""
    hotel_total = hotel_price_per_night * nights
    expenses_total = daily_expenses * nights
    total = flight_price + hotel_total + expenses_total
    return (
        f"💰 Расчёт бюджета:\n"
        f"  Авиабилеты: ${flight_price}\n"
        f"  Отель ({nights} ночей × ${hotel_price_per_night}): ${hotel_total}\n"
        f"  Ежедневные расходы ({nights} дней × ${daily_expenses}): ${expenses_total}\n"
        f"  ─────────────────────\n"
        f"  ИТОГО: ${total}"
    )


# ---------------------------------------------------------------------------
# Список всех инструментов для использования агентом
# ---------------------------------------------------------------------------

ALL_TOOLS = [search_weather, search_flights, search_hotels, search_attractions, calculate_budget]
