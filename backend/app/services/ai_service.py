import os
import logging
import requests

from dotenv import load_dotenv
from requests.exceptions import (
    RequestException,
    Timeout
)

load_dotenv()

logger = logging.getLogger(__name__)


OPENROUTER_URL = (
    "https://openrouter.ai/api/v1/chat/completions"
)

MODEL_NAME = (
    "nvidia/nemotron-3-super-120b-a12b:free"
)


# --- BUILD PROMPT ---

def build_analysis_prompt(comparison_data: list) -> dict:
    """
    Формирует system + user сообщение для AI.
    Возвращает dict {"system": ..., "user": ...}.

    Перед отправкой вычисляет сводную статистику из данных:
    тренд, топ-дни, аномалии, события, точность модели.
    """
    import statistics

    actuals   = [r["actual"]         for r in comparison_data]
    predicted = [r["predicted"]      for r in comparison_data]
    errors    = [r["absolute_error"] for r in comparison_data]
    anomalies = [r for r in comparison_data if r.get("is_anomaly")]
    events    = [r for r in comparison_data if r.get("event")]

    n = len(actuals)
    avg_rev  = statistics.mean(actuals) if actuals else 0
    mae      = statistics.mean(errors)  if errors  else 0
    mape     = statistics.mean(
        abs(a - p) / a * 100
        for a, p in zip(actuals, predicted) if a > 0
    ) if any(a > 0 for a in actuals) else 0

    # Линейный тренд: сравниваем первую и вторую половину периода
    half = n // 2
    if half >= 1:
        first_avg  = statistics.mean(actuals[:half])
        second_avg = statistics.mean(actuals[half:])
        trend_pct  = (second_avg - first_avg) / first_avg * 100 if first_avg else 0
        if trend_pct > 5:
            trend_text = f"рост +{trend_pct:.1f}% (2-я половина периода vs 1-я)"
        elif trend_pct < -5:
            trend_text = f"снижение {trend_pct:.1f}% (2-я половина vs 1-я)"
        else:
            trend_text = f"стабильно (изменение {trend_pct:+.1f}%)"
    else:
        trend_text = "недостаточно точек для оценки тренда"

    # Лучший и худший день
    best_day  = max(comparison_data, key=lambda r: r["actual"])
    worst_day = min(comparison_data, key=lambda r: r["actual"])

    # Строим читаемую таблицу (только значимые строки + все аномалии/события)
    table_rows = []
    important_dates = (
        {r["date"] for r in anomalies} |
        {r["date"] for r in events}    |
        {best_day["date"], worst_day["date"]}
    )
    for idx, row in enumerate(comparison_data):
        flags = []
        if row.get("is_anomaly"):
            flags.append("⚠ АНОМАЛИЯ")
        if row.get("event"):
            flags.append(f"📌 {row['event']}")
        flag_str = "  " + " | ".join(flags) if flags else ""
        # Показываем все дни с событиями/аномалиями, остальные — каждый 5-й
        if row["date"] in important_dates or idx % 5 == 0:
            dev_pct = (row["actual"] - row["predicted"]) / row["predicted"] * 100 \
                      if row["predicted"] else 0
            table_rows.append(
                f"{row['date']}  факт {row['actual']:>10,.0f} ₽"
                f"  прогноз {row['predicted']:>10,.0f} ₽"
                f"  откл {dev_pct:+.1f}%{flag_str}"
            )

    data_table = "\n".join(table_rows)

    # События — отдельным блоком для наглядности
    if events:
        events_block = "\n".join(
            f"  • {r['date']}: {r['event']}  (факт {r['actual']:,.0f} ₽  vs  ср. {avg_rev:,.0f} ₽)"
            for r in events
        )
    else:
        events_block = "  нет зафиксированных событий"

    def _anomaly_line(r: dict) -> str:
        if avg_rev:
            dev = (r["actual"] - avg_rev) / avg_rev * 100
            return f"  • {r['date']}: факт {r['actual']:,.0f} ₽  (откл. от ср. {dev:+.1f}%)"
        return f"  • {r['date']}: факт {r['actual']:,.0f} ₽"

    anomalies_block = (
        "\n".join(_anomaly_line(r) for r in anomalies)
        if anomalies else "  аномалий не обнаружено"
    )

    # ── SYSTEM MESSAGE ──
    system_msg = (
        "Ты — старший аналитик данных в компании fashion-ритейла. "
        "Ты умеешь читать метрики временных рядов, объяснять аномалии "
        "и давать конкретные бизнес-рекомендации. "
        "Пиши по-русски, чётко и профессионально. "
        "Не используй общие фразы — только факты из данных и выводы из них."
    )

    # ── USER MESSAGE ──
    user_msg = f"""## Сводная статистика периода ({n} дней)

| Показатель | Значение |
|---|---|
| Средняя дневная выручка | {avg_rev:,.0f} ₽ |
| Лучший день | {best_day['date']} — {best_day['actual']:,.0f} ₽ |
| Худший день | {worst_day['date']} — {worst_day['actual']:,.0f} ₽ |
| Тренд | {trend_text} |
| Аномалий (правило 2σ) | {len(anomalies)} |
| Событий в периоде | {len(events)} |
| MAE модели | {mae:,.0f} ₽ |
| MAPE модели | {mape:.1f}% |

## Зафиксированные события
{events_block}

## Обнаруженные аномалии
{anomalies_block}

## Данные по дням (все события/аномалии + выборка)
{data_table}

---

На основе этих данных напиши аналитический отчёт строго в следующей структуре:

**1. Общая динамика**
Опиши тренд (рост/падение/стабильность) с конкретными цифрами.

**2. Аномалии**
Для каждой аномалии: дата, отклонение в ₽ и %, вероятная причина (если есть событие — свяжи с ним; если нет — предположи).

**3. Влияние событий на продажи**
Если событий нет — пропусти раздел. Иначе: для каждого события сравни факт со средним по периоду, дай прирост/падение в % и оцени силу эффекта (сильный / умеренный / слабый).

**4. Точность ML-модели**
Оцени MAE и MAPE: хорошая ли точность для fashion-ритейла? Где модель ошиблась сильнее всего и почему?

**5. Рекомендации**
2–3 конкретных действия: что повторить, что избежать, на какой период обратить особое внимание.

Объём: 200–350 слов. Без вводных фраз типа «Конечно» или «Давайте рассмотрим»."""

    return {"system": system_msg, "user": user_msg}


# --- ASK AI ---

def ask_ai(
    prompt: str | dict
):
    """
    prompt может быть:
      - dict {"system": ..., "user": ...}  — system + user сообщения
      - str                                 — только user сообщение (legacy)
    """

    api_key = os.getenv(
        "OPENROUTER_API_KEY"
    )

    if not api_key:

        raise ValueError(
            "OPENROUTER_API_KEY is not configured"
        )

    if isinstance(prompt, dict):
        messages = [
            {"role": "system", "content": prompt["system"]},
            {"role": "user",   "content": prompt["user"]},
        ]
    else:
        messages = [{"role": "user", "content": prompt}]

    try:

        response = requests.post(

            url=OPENROUTER_URL,

            headers={

                "Authorization":
                    f"Bearer {api_key}",

                "Content-Type":
                    "application/json"
            },

            json={

                "model": MODEL_NAME,

                "messages": messages,
            },

            timeout=45,
        )

        response.raise_for_status()

        data = response.json()

        if "choices" not in data:

            logger.error(
                "Invalid AI response: %s",
                data
            )

            raise ValueError(
                "Invalid AI response format"
            )

        return (

            data["choices"][0]
            ["message"]
            ["content"]
        )

    except Timeout:

        logger.exception(
            "AI request timeout"
        )

        raise ValueError(
            "AI service timeout"
        )

    except RequestException as e:

        logger.exception(
            "AI request failed"
        )

        raise ValueError(
            f"AI request failed: {str(e)}"
        )

    except Exception as e:

        logger.exception(
            "Unexpected AI service error"
        )

        raise ValueError(
            str(e)
        )