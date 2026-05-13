import pandas as pd
import numpy as np
from datetime import datetime


def get_stats(df: pd.DataFrame) -> dict:
    yr = df["publish_year"].dropna()
    return {
        "total": len(df),
        "min_year": int(yr.min()) if not yr.empty else None,
        "max_year": int(yr.max()) if not yr.empty else None,
        "mean_year": round(yr.mean(), 1) if not yr.empty else None,
        "median_year": round(yr.median(), 1) if not yr.empty else None,
        "avg_rating": round(df["rating"].mean(), 2) if "rating" in df else None,
    }


def top5_bottom5(df: pd.DataFrame):
    yr = df.dropna(subset=["publish_year"])
    cols = ["title", "author", "publish_year", "subject", "rating"]
    cols = [c for c in cols if c in yr.columns]
    oldest = yr.nsmallest(5, "publish_year")[cols].reset_index(drop=True)
    newest = yr.nlargest(5, "publish_year")[cols].reset_index(drop=True)
    return oldest, newest


def top_subjects(df: pd.DataFrame, n=10) -> pd.DataFrame:
    vc = df["subject"].dropna().value_counts().head(n).reset_index()
    vc.columns = ["subject", "count"]  # explicit rename — safe across all pandas versions
    return vc


# ── ML Prediction (LinearRegression fallback when Prophet unavailable) ────────

def predict_trend(df: pd.DataFrame, periods=12):
    """
    Returns a DataFrame with columns [ds, yhat] predicting avg publish_year
    or book-count trend for the next `periods` months.
    Uses Prophet if available, falls back to LinearRegression.
    """
    yr_col = df["publish_year"].dropna()
    if len(yr_col) < 10:
        return pd.DataFrame()

    # Build monthly time-series: count of books per scraped year bucket
    df2 = df.dropna(subset=["publish_year"]).copy()
    df2["decade"] = (df2["publish_year"] // 10 * 10).astype(int)
    ts = df2.groupby("decade").size().reset_index(name="y")
    ts["ds"] = pd.to_datetime(ts["decade"].astype(str) + "-01-01")
    ts = ts.sort_values("ds").reset_index(drop=True)

    try:
        from prophet import Prophet  # type: ignore
        m = Prophet(yearly_seasonality=False, weekly_seasonality=False, daily_seasonality=False)
        m.fit(ts[["ds", "y"]])
        future = m.make_future_dataframe(periods=periods, freq="YE")
        forecast = m.predict(future)[["ds", "yhat"]]
        forecast["yhat"] = forecast["yhat"].clip(lower=0).round(0).astype(int)
        return forecast
    except Exception:
        pass

    try:
        from sklearn.linear_model import LinearRegression  # type: ignore
        X = np.arange(len(ts)).reshape(-1, 1)
        y = ts["y"].values
        model = LinearRegression().fit(X, y)
        future_X = np.arange(len(ts), len(ts) + periods).reshape(-1, 1)
        future_y = model.predict(future_X).clip(0).round(0).astype(int)

        last_date = ts["ds"].iloc[-1]
        future_dates = pd.date_range(start=last_date, periods=periods + 1, freq="YE")[1:]
        hist = ts[["ds", "y"]].rename(columns={"y": "yhat"})
        pred = pd.DataFrame({"ds": future_dates, "yhat": future_y})
        return pd.concat([hist, pred], ignore_index=True)
    except Exception:
        return pd.DataFrame()