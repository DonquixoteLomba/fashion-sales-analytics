import pandas as pd


def build_comparison(
    dates,
    actual,
    predicted
) -> list[dict]:

    comparison_df = pd.DataFrame({

        "date": dates,

        "actual": actual,

        "predicted": predicted
    })

    comparison_df["date"] = (
        pd.to_datetime(
            comparison_df["date"]
        )
        .dt.date
    )

    comparison_df = (

        comparison_df

        .groupby("date")

        .agg({
            "actual": "sum",
            "predicted": "sum"
        })

        .reset_index()
    )

    comparison_df["absolute_error"] = (
        comparison_df["actual"] - comparison_df["predicted"]
    ).abs()

    # --- ANOMALY DETECTION (2σ rule) ---
    mean = comparison_df["actual"].mean()
    std  = comparison_df["actual"].std()
    comparison_df["is_anomaly"] = (
        (comparison_df["actual"] - mean).abs() > 2 * std
    ) if std > 0 else False

    return [
        {
            "date":           str(row["date"]),
            "actual":         float(row["actual"]),
            "predicted":      float(row["predicted"]),
            "absolute_error": float(row["absolute_error"]),
            "is_anomaly":     bool(row["is_anomaly"]),
        }
        for _, row in comparison_df.iterrows()
    ]