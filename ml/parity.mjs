import fs from "node:fs";
import { forecastMonth } from "../src/ml/forecast.js";

const cases = JSON.parse(fs.readFileSync(process.argv[2]));
const errors = cases.map((c) => Math.abs(forecastMonth({
  expenses: c.expenses, bills: [], budget: c.budget, now: new Date(2026, 3, c.day),
}).predictedTotal - c.expected));
console.log(`${cases.length} cases, max difference: ${Math.max(...errors).toExponential(2)} EUR`);
