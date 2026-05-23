import pandas as pd


def make_features(
    df: pd.DataFrame,
    event_dates: set[str] | None = None,
) -> pd.DataFrame:
    """
    Добавляет к датафрейму (date, revenue) все признаки для ML-моделей.

    event_dates — множество строк 'YYYY-MM-DD', в которые были события
    (акции, распродажи и т.д.). Для этих дат признак is_event = 1,
    для всех остальных — 0.
    При прогнозировании будущего is_event проставляется в 0 автоматически
    (в generate_future_features), что устраняет перенос всплесков на будущее.
    """

    df = df.copy()

    df["date"] = pd.to_datetime(
        df["date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["date"]
    )

    df = df.sort_values("date")

    # --- TIME FEATURES ---

    df["day_number"] = (
        df["date"]
        - df["date"].min()
    ).dt.days

    df["day_of_week"] = (
        df["date"].dt.weekday
    )

    df["month"] = (
        df["date"].dt.month
    )

    df["weekend"] = (
        df["day_of_week"] >= 5
    ).astype(int)

    df["week_of_year"] = (
        df["date"].dt.isocalendar().week.astype(int)
    )

    # --- ONE HOT ENCODING ---

    dow = pd.get_dummies(
        df["day_of_week"],
        prefix="dow"
    )

    dow = dow.reindex(
        columns=[
            f"dow_{i}"
            for i in range(7)
        ],
        fill_value=0
    )

    df = pd.concat(
        [df, dow],
        axis=1
    )

    # --- LAG FEATURES ---

    df["lag1"]   = df["revenue"].shift(1)
    df["lag7"]   = df["revenue"].shift(7)
    df["lag14"]  = df["revenue"].shift(14)
    df["lag21"]  = df["revenue"].shift(21)

    # Сезонные лаги: заполняются NaN если данных меньше N дней.
    # Заполнение через rolling_mean_30 (лучшая доступная оценка),
    # чтобы dropna() в pipeline не уничтожал строки обучения.
    df["lag30"]  = df["revenue"].shift(30)
    df["lag182"] = df["revenue"].shift(182)
    df["lag364"] = df["revenue"].shift(364)  # 52 × 7 — тот же день недели год назад

    # --- ROLLING FEATURES ---

    df["rolling_mean_7"] = (
        df["revenue"].rolling(7).mean()
    )

    df["rolling_std_7"] = (
        df["revenue"].rolling(7).std()
    )

    df["rolling_mean_14"] = (
        df["revenue"].rolling(14).mean()
    )

    df["rolling_mean_30"] = (
        df["revenue"].rolling(30).mean()
    )

    # --- MONTH POSITION FEATURES ---

    df["month_start"] = (
        df["date"].dt.day <= 5
    ).astype(int)

    df["month_end"] = (
        df["date"].dt.day >= 25
    ).astype(int)

    # --- CLEANUP ---

    # Краткосрочные лаги: ffill достаточно — пропусков мало
    for col in ["lag1", "lag7", "lag14", "lag21"]:
        df[col] = df[col].ffill()

    df["rolling_mean_7"] = (
        df["rolling_mean_7"].ffill().fillna(df["revenue"])
    )
    df["rolling_mean_14"] = (
        df["rolling_mean_14"].ffill().fillna(df["revenue"])
    )
    df["rolling_mean_30"] = (
        df["rolling_mean_30"].ffill().fillna(df["revenue"])
    )
    df["rolling_std_7"] = df["rolling_std_7"].fillna(0)

    # Сезонные лаги: если данных меньше 30/182/364 дней,
    # NaN заменяется rolling_mean_30 (лучшая доступная оценка тренда).
    # Когда данных становится достаточно — используется реальное прошлогоднее значение.
    fallback = df["rolling_mean_30"]
    for col in ["lag30", "lag182", "lag364"]:
        df[col] = df[col].fillna(fallback).fillna(df["revenue"])

    # --- EVENT FEATURE ---
    # 1 если в этот день было событие, иначе 0.
    # Обнуляется при генерации будущих дат (generate_future_features),
    # поэтому аномальный всплеск не переносится в прогноз.

    _event_dates: set[str] = event_dates or set()
    df["is_event"] = (
        df["date"]
        .dt.strftime("%Y-%m-%d")
        .isin(_event_dates)
        .astype(int)
    )

    return df
