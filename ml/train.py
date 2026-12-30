"""Step 2: train a model that predicts the average variable spend per REMAINING day."""
import json
from datetime import date
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import RidgeCV
from sklearn.metrics import mean_absolute_error, r2_score

FEATURES = ["pace", "recent", "prevPace", "budgetPace", "dayFrac",
            "paceXday", "recentXday", "prevXday", "weekendShare"]


def features(day, days, year, month, daily, prev_pace, budget):
    pace = sum(daily[:day]) / day
    recent = sum(daily[max(0, day - 7):day]) / min(day, 7)
    prev = pace if prev_pace is None else prev_pace
    frac = day / days
    left = range(day + 1, days + 1)
    weekend = sum(date(year, month, d).weekday() >= 5 for d in left) / len(left)
    return [pace, recent, prev, budget / days, frac, pace * frac, recent * frac, prev * frac, weekend]


df = pd.read_csv("ml/synthetic_expenses.csv")
X, y, meta = [], [], []
for student, s in df.groupby("student"):
    prev_pace = None
    for index, m in s.groupby("month_index"):
        year, month, _ = map(int, m.date.iloc[0].split("-"))
        days = pd.Period(f"{year}-{month:02d}").days_in_month
        day_of = m.date.str[-2:].astype(int).to_numpy()
        amounts = m.amount.to_numpy()
        daily = np.bincount(day_of - 1, weights=amounts, minlength=days)
        budget = m.variable_budget.iloc[0]
        for day in range(1, days):
            X.append(features(day, days, year, month, daily, prev_pace, budget))
            y.append(daily[day:].sum() / (days - day))
            meta.append((student, day, days, daily[:day].sum(), daily.sum()))
        prev_pace = daily.sum() / days

X, y, meta = np.array(X), np.array(y), np.array(meta)
# Split by student, so the same person never appears in two sets.
train, calib, test = meta[:, 0] < 1050, (meta[:, 0] >= 1050) & (meta[:, 0] < 1275), meta[:, 0] >= 1275

ridge = RidgeCV(alphas=np.logspace(-3, 3, 13)).fit(X[train], y[train])
boost = HistGradientBoostingRegressor(random_state=0).fit(X[train], y[train])


def month_total(rate, mask):
    return meta[mask, 3] + np.maximum(rate, 0) * (meta[mask, 2] - meta[mask, 1])


metrics = {}
for name, rate in {"baseline_current_pace": X[test, 0], "ridge": ridge.predict(X[test]),
                   "gradient_boosting": boost.predict(X[test])}.items():
    total = month_total(rate, test)
    metrics[name] = {"month_total_MAE_eur": round(float(mean_absolute_error(meta[test, 4], total)), 2),
                     "month_total_R2": round(float(r2_score(meta[test, 4], total)), 3)}

# Uncertainty: quantiles of calibration errors, per part of the month.
residual = y[calib] - np.maximum(ridge.predict(X[calib]), 0)
bins = np.minimum((X[calib, 4] * 5).astype(int), 4)
quantiles = [np.quantile(residual[bins == b], np.linspace(0.01, 0.99, 50)).round(4).tolist() for b in range(5)]

json.dump({"features": FEATURES, "intercept": float(ridge.intercept_),
           "coefficients": ridge.coef_.tolist(), "residualQuantiles": quantiles},
          open("src/ml/model.json", "w"))
json.dump(metrics, open("ml/metrics.json", "w"), indent=2)
print(json.dumps(metrics, indent=2))
