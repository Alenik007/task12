"""
Проект 12: Эволюция архитектуры — Workflow vs. Автономный Агент
================================================================

Веб-приложение Streamlit для сравнения двух подходов к AI-планированию путешествий:
  1. Жёсткий Воркфлоу (детерминированная цепочка)
  2. Автономный Агент (ReAct — Reason + Act)
"""

import os
import time
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from workflow import run_workflow
from agent import run_agent

# ---------------------------------------------------------------------------
# Конфигурация страницы
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Проект 12: Workflow vs. Agent",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Стили
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
    }
    .step-card {
        background: #f8f9fa;
        border-left: 4px solid #4CAF50;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0 8px 8px 0;
    }
    .agent-step-card {
        background: #fff3e0;
        border-left: 4px solid #FF9800;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 0 8px 8px 0;
    }
    .metric-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.2rem;
        border-radius: 12px;
        text-align: center;
        margin: 0.5rem 0;
    }
    .metric-box h3 {
        margin: 0;
        font-size: 2rem;
        color: white;
    }
    .metric-box p {
        margin: 0;
        opacity: 0.9;
        color: white;
    }
    .comparison-table th {
        background-color: #4CAF50;
        color: white;
    }
    div[data-testid="stExpander"] details summary p {
        font-size: 1rem;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Сайдбар — настройки
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Настройки")

    # API-ключ загружается ТОЛЬКО из .env файла (безопасно)
    api_key = os.getenv("OPENAI_API_KEY", "")
    if api_key:
        st.success("🔑 API-ключ загружен из .env")
    else:
        st.error("🔑 API-ключ не найден. Создайте файл `.env` с переменной `OPENAI_API_KEY`.")

    st.divider()
    st.header("🌍 Параметры поездки")

    city = st.selectbox(
        "Город назначения",
        ["Париж", "Рим", "Токио", "Лондон", "Барселона", "Стамбул"],
        index=0,
    )

    days = st.slider("Количество дней", min_value=1, max_value=14, value=5)

    st.divider()
    st.header("🔬 Режим запуска")

    run_mode = st.radio(
        "Что запустить?",
        [
            "Оба подхода (сравнение)",
            "Только Воркфлоу",
            "Только Агент",
        ],
        index=0,
    )

    run_button = st.button("🚀 Запустить", use_container_width=True, type="primary")

    st.divider()
    st.caption(
        "Проект 12 — Эволюция архитектуры\n\n"
        "Сравнение детерминированных цепочек (Workflow) "
        "и вероятностных автономных агентов (Agent)."
    )

# ---------------------------------------------------------------------------
# Заголовок
# ---------------------------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>🧭 Workflow vs. Автономный Агент</h1>
    <p style="font-size: 1.2rem; color: #666;">
        Сравнение двух подходов к AI-архитектуре на примере планирования путешествий
    </p>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Табы для информации
# ---------------------------------------------------------------------------
tab_main, tab_report, tab_about = st.tabs(["📊 Результаты", "📋 Сравнительный отчёт", "ℹ️ О проекте"])

with tab_about:
    st.markdown("""
    ## Описание проекта

    Этот проект демонстрирует **фундаментальную разницу** между двумя архитектурными подходами
    в AI-системах:

    ### 🔗 Жёсткий Воркфлоу (Hard-Coded Workflow)
    - Разработчик **заранее определяет** поток выполнения
    - Шаги выполняются **последовательно**, один за другим
    - Выход каждого шага **строго передаётся** на вход следующего
    - Система **не может** вернуться назад или пропустить шаг
    - Работает как **конвейер** (pipeline)

    ### 🤖 Автономный Агент (Autonomous Agent)
    - **LLM сама определяет** поток выполнения
    - Использует концепцию **ReAct** (Reason + Act)
    - Агент **сам решает**: какой инструмент вызвать, в каком порядке
    - Может **адаптироваться**: например, при дожде рекомендует музеи вместо парков
    - Может **повторить** поиск с другими параметрами

    ### 🎯 Сценарий
    **Планирование путешествия**: поиск погоды, авиабилетов, отелей,
    достопримечательностей и расчёт бюджета.

    ### 🛠️ Технологии
    - **LangChain** — фреймворк для LLM-приложений
    - **OpenAI GPT-4o-mini** — языковая модель
    - **Streamlit** — веб-интерфейс
    - **LCEL** — LangChain Expression Language (для воркфлоу)
    - **ReAct Agent** — автономный цикл (для агента)
    """)


with tab_report:
    st.markdown("""
    ## 📋 Сравнительный анализ: Workflow vs. Agent

    | Критерий | Жёсткий Воркфлоу (Workflow) | Автономный Агент (Agent) |
    |---|---|---|
    | **Предсказуемость** | **Высокая.** Каждый запуск выполняет одинаковую последовательность шагов. Результат детерминирован (за исключением LLM-генерации текста). | **Низкая.** Агент может выбрать разный порядок действий, пропустить шаги или добавить дополнительные. Каждый запуск может быть уникальным. |
    | **Гибкость** | **Низкая.** Если пользователь задаст нестандартный вопрос (например, «а что если ехать поездом?»), воркфлоу всё равно будет искать авиабилеты — это прописано в коде. | **Высокая.** Агент может адаптироваться: при дожде ищет музеи вместо парков, может изменить стратегию на основе промежуточных результатов. |
    | **Стоимость (Токены)** | **Низкая.** Один вызов LLM в конце для генерации текста. Промежуточные шаги — обычные вызовы функций. | **Высокая.** Каждая итерация цикла — вызов LLM. Агент генерирует «мысли» (Thoughts) на каждом шаге. 5-8 итераций = 5-8 вызовов LLM. |
    | **Скорость (Latency)** | **Высокая.** Один вызов LLM + быстрые вызовы функций. Типичное время: 2-5 секунд. | **Низкая.** Множественные вызовы LLM в цикле. Типичное время: 10-30 секунд. |
    | **Сложность отладки** | **Низкая.** Каждый шаг изолирован, легко найти ошибку. Линейный поток = простой дебаг. | **Высокая.** Агент может зациклиться, вызвать инструмент с неверными параметрами. Нужна защита от зацикливания (max_iterations). |

    ---

    ### Когда использовать какой подход?

    | Ситуация | Рекомендация |
    |---|---|
    | Задача чётко определена, шаги известны заранее | ✅ Воркфлоу |
    | Нужна максимальная надёжность и предсказуемость | ✅ Воркфлоу |
    | Задача может меняться в зависимости от промежуточных данных | ✅ Агент |
    | Нужно обрабатывать нестандартные запросы | ✅ Агент |
    | Бюджет на токены ограничен | ✅ Воркфлоу |
    | Задача требует «рассуждений» и принятия решений | ✅ Агент |

    ---

    ### Плюсы и минусы

    **Жёсткий Воркфлоу:**
    - ✅ Быстрый и предсказуемый
    - ✅ Экономичен по токенам
    - ✅ Легко тестировать и отлаживать
    - ❌ Негибкий — не адаптируется к контексту
    - ❌ Может выдать нерелевантные рекомендации (парки при дожде)
    - ❌ Требует ручного обновления при изменении требований

    **Автономный Агент:**
    - ✅ Гибкий и адаптивный
    - ✅ Может обрабатывать нестандартные ситуации
    - ✅ Принимает решения на основе контекста
    - ❌ Непредсказуемый результат
    - ❌ Дорогой по токенам
    - ❌ Может зациклиться
    - ❌ Сложнее отлаживать
    """)


# ---------------------------------------------------------------------------
# Основной контент — результаты запуска
# ---------------------------------------------------------------------------
with tab_main:
    if not run_button:
        st.info(
            "👈 Настройте параметры в боковой панели и нажмите **Запустить**, "
            "чтобы увидеть результаты."
        )

    elif not api_key:
        st.error(
            "❌ OpenAI API Key не найден. Создайте файл `.env` в корне проекта:\n\n"
            "```\nOPENAI_API_KEY=sk-...\n```"
        )

    else:
        city_lower = city.lower()

        # ─── Запуск Воркфлоу ────────────────────────────────────────────
        workflow_result = None
        agent_result = None

        if run_mode in ["Оба подхода (сравнение)", "Только Воркфлоу"]:
            st.markdown("---")
            st.markdown("## 🔗 Жёсткий Воркфлоу (Hard-Coded Workflow)")
            st.caption("Последовательная детерминированная цепочка: каждый шаг фиксирован разработчиком")

            with st.spinner("⏳ Воркфлоу выполняется..."):
                try:
                    workflow_result = run_workflow(city_lower, days, api_key)
                except Exception as e:
                    st.error(f"Ошибка воркфлоу: {e}")
                    workflow_result = None

            if workflow_result:
                # Метрики
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                    <div class="metric-box">
                        <h3>{len(workflow_result['steps'])}</h3>
                        <p>Шагов выполнено</p>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""
                    <div class="metric-box">
                        <h3>{workflow_result['total_duration_ms']} мс</h3>
                        <p>Общее время</p>
                    </div>
                    """, unsafe_allow_html=True)
                with col3:
                    st.markdown(f"""
                    <div class="metric-box">
                        <h3>1</h3>
                        <p>Вызовов LLM</p>
                    </div>
                    """, unsafe_allow_html=True)

                # Шаги (лог)
                with st.expander("📜 Лог выполнения (Trace)", expanded=False):
                    for step in workflow_result["steps"]:
                        st.markdown(f"""
                        <div class="step-card">
                            <strong>{step['name']}</strong>
                            <br><small>⏱️ {step['duration_ms']} мс</small>
                            <pre style="white-space: pre-wrap; margin-top: 0.5rem;">{step['result'][:500]}</pre>
                        </div>
                        """, unsafe_allow_html=True)

                # Итоговый план
                with st.expander("📝 Итоговый план поездки", expanded=True):
                    st.markdown(workflow_result["final_plan"])

        # ─── Запуск Агента ──────────────────────────────────────────────
        if run_mode in ["Оба подхода (сравнение)", "Только Агент"]:
            st.markdown("---")
            st.markdown("## 🤖 Автономный Агент (ReAct)")
            st.caption("Агент сам решает, какие инструменты вызвать и в каком порядке")

            with st.spinner("⏳ Агент работает (может занять 10-30 секунд)..."):
                try:
                    agent_result = run_agent(city_lower, days, api_key)
                except Exception as e:
                    st.error(f"Ошибка агента: {e}")
                    agent_result = None

            if agent_result:
                # Метрики
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                    <div class="metric-box">
                        <h3>{agent_result['iterations']}</h3>
                        <p>Итераций ReAct</p>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""
                    <div class="metric-box">
                        <h3>{agent_result['total_duration_ms']} мс</h3>
                        <p>Общее время</p>
                    </div>
                    """, unsafe_allow_html=True)
                with col3:
                    st.markdown(f"""
                    <div class="metric-box">
                        <h3>{agent_result['iterations']}</h3>
                        <p>Вызовов LLM</p>
                    </div>
                    """, unsafe_allow_html=True)

                # Шаги агента (лог)
                with st.expander("📜 Лог выполнения агента (Trace)", expanded=False):
                    for step in agent_result["steps"]:
                        thought_html = ""
                        if step.get("thought"):
                            thought_html = f"<br>💭 <em>{step['thought'][:200]}</em>"
                        st.markdown(f"""
                        <div class="agent-step-card">
                            <strong>{step['name']}</strong>
                            {thought_html}
                            <br>🎯 <code>{step.get('action', '')}</code>
                            <br><small>⏱️ {step['duration_ms']} мс</small>
                            <pre style="white-space: pre-wrap; margin-top: 0.5rem;">{step['result'][:500]}</pre>
                        </div>
                        """, unsafe_allow_html=True)

                # Итоговый план
                with st.expander("📝 Итоговый план поездки (от Агента)", expanded=True):
                    st.markdown(agent_result["final_plan"])

        # ─── Сравнение (если запущены оба) ──────────────────────────────
        if workflow_result and agent_result:
            st.markdown("---")
            st.markdown("## ⚖️ Сравнение результатов")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### 🔗 Воркфлоу")
                st.metric("Время выполнения", f"{workflow_result['total_duration_ms']} мс")
                st.metric("Количество шагов", len(workflow_result["steps"]))
                st.metric("Вызовов LLM", "1")
                st.success("✅ Предсказуемый, быстрый, экономичный")
                st.warning("⚠️ Негибкий — не адаптируется к контексту")

            with col2:
                st.markdown("### 🤖 Агент")
                st.metric("Время выполнения", f"{agent_result['total_duration_ms']} мс")
                st.metric("Количество итераций", agent_result["iterations"])
                st.metric("Вызовов LLM", agent_result["iterations"])
                st.success("✅ Гибкий, адаптивный, контекстно-зависимый")
                st.warning("⚠️ Медленнее, дороже, менее предсказуемый")

            # Разница по времени
            time_diff = agent_result["total_duration_ms"] - workflow_result["total_duration_ms"]
            if time_diff > 0:
                st.info(
                    f"⏱️ Агент работал на **{time_diff} мс** дольше воркфлоу "
                    f"(в **{agent_result['total_duration_ms'] / max(workflow_result['total_duration_ms'], 1):.1f}x** раз)."
                )
            else:
                st.info(f"⏱️ Воркфлоу работал на **{abs(time_diff)} мс** дольше агента.")
