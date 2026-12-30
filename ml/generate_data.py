"""Step 1: synthetic student spending (variable expenses only; fixed bills are handled by the app)."""
import csv
import numpy as np

SEED, STUDENTS, MONTHS = 42, 1500, 4
MONTH_DAYS = [(2026, 1, 31), (2026, 2, 28), (2026, 3, 31), (2026, 4, 30)]


def weekday(year, month, day):
    from datetime import date
    return date(year, month, day).weekday()  # 5, 6 = weekend


def generate():
    rng = np.random.default_rng(SEED)
    rows = []
    for student in range(STUDENTS):
        rate = rng.lognormal(np.log(9), 0.45)           # typical EUR per day
        budget = rate * 30 * rng.uniform(0.75, 1.35)    # budget left after fixed bills
        weekend = rng.uniform(1.0, 1.9)                 # weekend effect
        frontload = rng.uniform(0.0, 0.5)               # spends more right after allowance
        restraint = rng.uniform(0.6, 1.0)               # slows down near the limit
        for index in range(MONTHS):
            year, month, days = MONTH_DAYS[index]
            mood = rng.lognormal(0, 0.15)
            spent = 0.0
            for day in range(1, days + 1):
                factor = mood * (1 + frontload * (0.5 - day / days))
                if weekday(year, month, day) >= 5:
                    factor *= weekend
                if spent > 0.85 * budget:
                    factor *= restraint
                for _ in range(rng.poisson(1.3)):
                    amount = round(max(0.8, rng.gamma(2.0, rate / 2.9) * factor), 2)
                    spent += amount
                    rows.append((student, index, f"{year}-{month:02d}-{day:02d}", amount, round(budget, 2)))
                if rng.random() < 0.025:                # occasional large purchase
                    amount = round(rng.uniform(25, 90), 2)
                    spent += amount
                    rows.append((student, index, f"{year}-{month:02d}-{day:02d}", amount, round(budget, 2)))
    return rows


if __name__ == "__main__":
    with open("ml/synthetic_expenses.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["student", "month_index", "date", "amount", "variable_budget"])
        writer.writerows(generate())
