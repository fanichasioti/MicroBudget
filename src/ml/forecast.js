// Step 3: runs the model trained in ml/train.py directly in the browser.
import model from "./model.json";

const sum = (values) => values.reduce((total, value) => total + value, 0);
const key = (year, month) => `${year}-${String(month).padStart(2, "0")}`;
const normalize = (text) => String(text ?? "").trim().toLocaleLowerCase("el-GR");

export function forecastMonth({ expenses, bills, budget, now = new Date() }) {
  const year = now.getFullYear();
  const month = now.getMonth() + 1;
  const day = now.getDate();
  const days = new Date(year, month, 0).getDate();
  const current = key(year, month);
  const previousDate = new Date(year, month - 2, 1);
  const previous = key(previousDate.getFullYear(), previousDate.getMonth() + 1);
  const billNames = new Set(bills.map((bill) => normalize(bill.name)));
  const isFixed = (e) => Boolean(e.recurringBillId) || billNames.has(normalize(e.description));
  const inMonth = (prefix) => expenses.filter((e) => e.date.startsWith(prefix));

  const thisMonth = inMonth(current);
  const variable = thisMonth.filter((e) => !isFixed(e) && Number(e.date.slice(8)) <= day);
  const lastMonth = inMonth(previous).filter((e) => !isFixed(e));
  if (!(day >= 3 && variable.length >= 3) && lastMonth.length < 5) return { ready: false };

  // Bills already entered + bills still due this month.
  const fixedSpent = sum(thisMonth.filter(isFixed).map((e) => e.amount));
  const unpaid = sum(bills
    .filter((bill) => bill.paidMonth !== current
      && !thisMonth.some((e) => normalize(e.description) === normalize(bill.name)))
    .map((bill) => bill.amount));
  const fixed = fixedSpent + unpaid;
  // Future-dated expenses already entered count as known spending.
  const planned = sum(thisMonth.filter((e) => !isFixed(e) && Number(e.date.slice(8)) > day).map((e) => e.amount));
  const spent = sum(variable.map((e) => e.amount));
  const daysLeft = days - day;

  let rate = 0;
  let probability = null;
  if (daysLeft > 0) {
    const last7 = variable.filter((e) => Number(e.date.slice(8)) > day - 7);
    const pace = spent / day;
    const recent = sum(last7.map((e) => e.amount)) / Math.min(day, 7);
    const prevDays = new Date(previousDate.getFullYear(), previousDate.getMonth() + 1, 0).getDate();
    const prev = lastMonth.length >= 5 ? sum(lastMonth.map((e) => e.amount)) / prevDays : pace;
    const frac = day / days;
    let weekends = 0;
    for (let d = day + 1; d <= days; d += 1) {
      if ([0, 6].includes(new Date(year, month - 1, d).getDay())) weekends += 1;
    }
    const x = [pace, recent, prev, Math.max(budget - fixed, 0) / days, frac,
      pace * frac, recent * frac, prev * frac, weekends / daysLeft];
    rate = Math.max(0, x.reduce((total, value, i) => total + value * model.coefficients[i], model.intercept));
    const errors = model.residualQuantiles[Math.min(Math.floor(frac * 5), 4)];
    const allowed = (budget - fixed - spent - planned) / daysLeft;
    probability = errors.filter((error) => Math.max(rate + error, 0) > allowed).length / errors.length;
  }

  const predictedTotal = fixed + spent + planned + rate * daysLeft;
  if (probability === null) probability = predictedTotal > budget ? 1 : 0;

  const totals = {};
  variable.forEach((e) => { totals[e.category] = (totals[e.category] ?? 0) + e.amount; });
  const [topCategory] = Object.entries(totals).sort((a, b) => b[1] - a[1])[0] ?? [null];

  return {
    ready: true, predictedTotal, probability, daysLeft, rate, fixed,
    dailyCut: daysLeft > 0 ? Math.max(predictedTotal - budget, 0) / daysLeft : 0,
    topCategory,
  };
}
