"""
Часть 2: Автономный Агент (The Autonomous Agent)
=================================================

Реализация планирования путешествия как автономного ReAct-агента.

В отличие от жёсткого воркфлоу, здесь LLM САМА решает:
  - Какой инструмент вызвать?
  - В каком порядке?
  - Достаточно ли информации?
  - Нужно ли изменить стратегию? (например, искать музеи вместо парков при дожде)

Используется концепция ReAct (Reason + Act):
  1. Модель получает системный промпт и набор инструментов
  2. На каждом шаге модель "думает" (Thought) и выбирает действие (Action)
  3. Результат действия передаётся обратно модели
  4. Цикл продолжается, пока агент не решит, что задача выполнена
"""

import time
from typing import Any

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from tools import ALL_TOOLS


AGENT_SYSTEM_PROMPT = """\
Ты — профессиональный турагент-помощник. Твоя цель — спланировать идеальную поездку \
для пользователя, используя доступные инструменты.

Правила работы:
1. Сначала узнай погоду в городе назначения — это повлияет на рекомендации.
2. Если ожидается дождь — рекомендуй крытые достопримечательности (музеи, галереи).
3. Если погода хорошая — предлагай прогулки, парки, открытые площадки.
4. Подбери оптимальные авиабилеты и отели.
5. Рассчитай примерный бюджет поездки.
6. В конце составь подробный план поездки по дням.

Ты сам решаешь, какие инструменты вызывать и в каком порядке. \
Ты можешь вызвать инструмент повторно с другими параметрами, если нужно. \
Когда собрано достаточно информации — составь финальный план.

Отвечай на русском языке. Используй эмодзи для наглядности.\
"""


def run_agent(city: str, days: int, api_key: str) -> dict[str, Any]:
    """
    Запускает автономного ReAct-агента для планирования путешествия.

    Возвращает словарь с:
      - steps: список шагов [{name, thought, action, result, duration_ms}]
      - final_plan: итоговый текст от агента
      - total_duration_ms: общее время выполнения
      - iterations: количество итераций цикла ReAct
    """
    total_start = time.time()
    steps = []
    iteration = 0
    max_iterations = 15  # защита от зацикливания

    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        api_key=api_key,
    ).bind_tools(ALL_TOOLS)

    # Формируем начальное сообщение
    messages = [
        {"role": "system", "content": AGENT_SYSTEM_PROMPT},
        {"role": "human", "content": (
            f"Спланируй мне поездку в город {city} на {days} дней. "
            f"Учти погоду, подбери билеты и отель, составь маршрут по "
            f"достопримечательностям и рассчитай бюджет."
        )},
    ]

    final_plan = ""

    # ─── Цикл ReAct ─────────────────────────────────────────────────────
    while iteration < max_iterations:
        iteration += 1
        t0 = time.time()

        # Агент «думает» и решает, что делать
        response = llm.invoke(messages)
        messages.append(response)

        # Если нет вызовов инструментов — агент закончил
        if not response.tool_calls:
            final_plan = response.content
            steps.append({
                "name": f"🧠 Итерация {iteration}: Финальный ответ",
                "thought": "Агент решил, что собрал достаточно информации",
                "action": "Генерация финального плана",
                "result": final_plan[:200] + "..." if len(final_plan) > 200 else final_plan,
                "duration_ms": round((time.time() - t0) * 1000),
            })
            break

        # Обрабатываем каждый вызов инструмента
        for tool_call in response.tool_calls:
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            # Находим нужный инструмент
            tool_fn = None
            for t in ALL_TOOLS:
                if t.name == tool_name:
                    tool_fn = t
                    break

            if tool_fn is None:
                tool_result = f"Ошибка: инструмент '{tool_name}' не найден."
            else:
                tool_result = tool_fn.invoke(tool_args)

            # Добавляем результат в историю
            messages.append(
                ToolMessage(content=str(tool_result), tool_call_id=tool_call["id"])
            )

            # Определяем «мысль» агента из контекста
            thought_text = ""
            if response.content:
                thought_text = response.content

            steps.append({
                "name": f"🔄 Итерация {iteration}: Вызов {tool_name}",
                "thought": thought_text if thought_text else "(Агент решил использовать инструмент)",
                "action": f"{tool_name}({tool_args})",
                "result": str(tool_result),
                "duration_ms": round((time.time() - t0) * 1000),
            })

    else:
        # Если цикл завершился по max_iterations
        final_plan = (
            "⚠️ Агент достиг максимального числа итераций. "
            "Вот что удалось собрать:\n\n" +
            "\n".join(s["result"] for s in steps)
        )

    total_duration = round((time.time() - total_start) * 1000)

    return {
        "steps": steps,
        "final_plan": final_plan,
        "total_duration_ms": total_duration,
        "iterations": iteration,
    }
