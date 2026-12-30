"""Writes test cases with the Python prediction; ml/parity.mjs checks that the app agrees."""
import json, sys
from datetime import date
import numpy as np, pandas as pd
sys.path.insert(0, "ml")

model = json.load(open("src/ml/model.json"))
src = open("ml/train.py").read()
exec(src[src.index("def features"):src.index("df = pd.read_csv")])
df = pd.read_csv("ml/synthetic_expenses.csv")
cases = []
for student in range(1400, 1450):
    s = df[df.student == student]
    prev, cur = s[s.month_index == 2], s[s.month_index == 3]
    day = 3 + student % 25
    daily = np.bincount(cur.date.str[-2:].astype(int) - 1, weights=cur.amount, minlength=30)
    x = features(day, 30, 2026, 4, daily, prev.amount.sum() / 31, cur.variable_budget.iloc[0])
    rate = max(0, model["intercept"] + float(np.dot(x, model["coefficients"])))
    cases.append({"day": day, "budget": float(cur.variable_budget.iloc[0]),
                  "expected": float(daily[:day].sum() + rate * (30 - day)),
                  "expenses": [{"date": r.date, "amount": r.amount, "category": "Φαγητό", "description": "x"}
                               for r in pd.concat([prev, cur[cur.date.str[-2:].astype(int) <= day]]).itertuples()]})
json.dump(cases, open("/tmp/cases.json", "w"))
