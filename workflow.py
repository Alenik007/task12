"""
Часть 1: Жёсткий Воркфлоу (Hard-Coded Workflow)
=================================================

Реализация планирования путешествия как последовательной детерминированной
цепочки с использованием LCEL (LangChain Expression Language).

Поток выполнения ФИКСИРОВАН разработчиком:
  Ввод (город, кол-во дней)
    -> Шаг 1: Поиск погоды
    -> Шаг 2: Поиск авиабилетов
    -> Шаг 3: Поиск отелей
    -> Шаг 4: Поиск достопримечательностей
    -> Шаг 5: Расчёт бюджета
    -> Шаг 6: LLM генерирует итоговый план поездки
  Вывод

Система НЕ МОЖЕТ "решить" вернуться назад, пропустить шаг или изменить порядок.
Она работает как конвейер (pipeline).
"""

import time
import json
from typing import Any

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from tools import (
    search_weather,
    search_flights,
    search_hotels,
    search_attractions,
    calculate_budget,
)


def run_workflow(city: str, days: int, api_key: str) -> dict[str, Any]:
    """
    Запускает жёсткий воркфлоу планирования путешествия.

    Возвращает словарь с:
      - steps: список шагов [{name, result, duration_ms}]
      - final_plan: итоговый текст от LLM
      - total_duration_ms: общее время выполнения
      - total_tokens: приблизительное кол-во токенов (из LLM-шага)
    """
    steps = []
    total_start = time.time()

    # ─── Шаг 1: Поиск погоды ────────────────────────────────────────────
    t0 = time.time()
    weather_result = search_weather.invoke({"city": city})
    steps.append({
        "name": "🌤️ Шаг 1: Поиск погоды",
        "result": weather_result,
        "duration_ms": round((time.time() - t0) * 1000),
    })

    # ─── Шаг 2: Поиск авиабилетов ───────────────────────────────────────
    t0 = time.time()
    flights_result = search_flights.invoke({"city": city})
    steps.append({
        "name": "✈️ Шаг 2: Поиск авиабилетов",
        "result": flights_result,
        "duration_ms": round((time.time() - t0) * 1000),
    })

    # ─── Шаг 3: Поиск отелей ────────────────────────────────────────────
    t0 = time.time()
    hotels_result = search_hotels.invoke({"city": city})
    steps.append({
        "name": "🏨 Шаг 3: Поиск отелей",
        "result": hotels_result,
        "duration_ms": round((time.time() - t0) * 1000),
    })

    # ─── Шаг 4: Поиск достопримечательностей ────────────────────────────
    t0 = time.time()
    attractions_result = search_attractions.invoke({"city": city})
    steps.append({
        "name": "🏛️ Шаг 4: Поиск достопримечательностей",
        "result": attractions_result,
        "duration_ms": round((time.time() - t0) * 1000),
    })

    # ─── Шаг 5: Расчёт бюджета ──────────────────────────────────────────
    t0 = time.time()
    budget_result = calculate_budget.invoke({
        "flight_price": 300,         # берём среднюю цену
        "hotel_price_per_night": 120,  # берём среднюю цену
        "nights": days,
        "daily_expenses": 50,
    })
    steps.append({
        "name": "💰 Шаг 5: Расчёт бюджета",
        "result": budget_result,
        "duration_ms": round((time.time() - t0) * 1000),
    })

    # ─── Шаг 6: LLM генерирует итоговый план ────────────────────────────
    t0 = time.time()

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        api_key=api_key,
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Ты — профессиональный турагент. На основании собранных данных "
         "составь красивый и подробный план путешествия на русском языке. "
         "Включи рекомендации по погоде, лучший рейс, лучший отель, "
         "маршрут по достопримечательностям на каждый день и итоговый бюджет. "
         "Используй эмодзи для наглядности."),
        ("human",
         "Город: {city}\nДней: {days}\n\n"
         "Данные о погоде:\n{weather}\n\n"
         "Авиабилеты:\n{flights}\n\n"
         "Отели:\n{hotels}\n\n"
         "Достопримечательности:\n{attractions}\n\n"
         "Бюджет:\n{budget}\n\n"
         "Составь подробный план поездки."),
    ])

    chain = prompt | llm | StrOutputParser()

    final_plan = chain.invoke({
        "city": city,
        "days": days,
        "weather": weather_result,
        "flights": flights_result,
        "hotels": hotels_result,
        "attractions": attractions_result,
        "budget": budget_result,
    })

    steps.append({
        "name": "📝 Шаг 6: Генерация итогового плана (LLM)",
        "result": final_plan,
        "duration_ms": round((time.time() - t0) * 1000),
    })

    total_duration = round((time.time() - total_start) * 1000)

    return {
        "steps": steps,
        "final_plan": final_plan,
        "total_duration_ms": total_duration,
    }
