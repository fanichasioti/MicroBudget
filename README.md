# MicroBudget

MicroBudget helps students track their expenses and manage a monthly budget.

## Run locally

```sh
npm install
npm run dev
```

Create a production build with `npm run build`, or preview it with `npm run preview`.

## Data and privacy

Profile details, expenses, monthly bills, notification history, connected-app
selections, savings goals, color theme, and the budget are stored in this
browser's local storage. No account service or remote API is used. Bill
reminders are checked while the app is open; browser notifications require
permission and a supported browser. Monthly expense exports are downloaded as
CSV, and sample data can be loaded from the profile menu without replacing
existing personal records. Income entries, the selected dashboard month, and
savings simulator settings are also saved locally.

Smart Deals, promo codes, expiry dates, and estimated savings are illustrative
examples, not verified live offers. Marking a deal as used adds its estimated
savings to the local counter. App connection toggles are local preferences and
do not authenticate with third-party services. Deal links open the brands'
external websites.


## Month-end forecast model

The dashboard predicts total spending at the end of the current month, the
probability of exceeding the budget, and the daily cut needed to stay within it.

1. **Synthetic data:** `ml/generate_data.py` simulates 1,500 students over 4 months
   (different daily spending levels, weekend effect, higher spending early in the
   month, occasional large purchases, slowing down near the budget).
2. **Training:** `ml/train.py` fits a ridge regression that predicts the average
   non-bill spend per remaining day. Data is split by student (70% train, 15% used
   to estimate uncertainty, 15% test).
3. **Connection:** the coefficients are saved to `src/ml/model.json` and
   `src/ml/forecast.js` applies them in the browser. Fixed bills are added separately.

| Test set | Month total MAE | R² |
| --- | --- | --- |
| Baseline (keep current daily pace) | 88.39 € | -0.04 |
| Ridge regression (used in the app) | 43.23 € | 0.85 |
| Gradient boosting | 43.26 € | 0.85 |

Reproduce (needs Python with numpy, pandas, scikit-learn):

```sh
python ml/generate_data.py
python ml/train.py
python ml/parity.py && node ml/parity.mjs /tmp/cases.json   # macOS/Linux
```

## Fixed in this version

- A notification showed Italian text ("scade oggi").
- The expense form lacked the "Συνδρομές" category used by bills.
- Deleting a bill's payment expense left the bill marked as paid.
- Importing a backup with malformed expenses was accepted.
- New income defaulted to the 1st of the month instead of today.

## Known issues and limitations

- **Model trained only on synthetic data.** The metrics show how well it learns the
  simulator, not how accurate it is for real students. No real data was available.
  It assumes expenses are logged regularly; missing entries lower the forecast.
- **Bills are matched by name.** A manually entered expense is treated as a bill only
  if its description equals the bill's name. Otherwise a bill may be counted twice.
- **Reminders work only while the app is open.** Background push needs a server,
  which this local-only app does not have.
- **Deals and app connections are illustrative.** Live offers and account linking
  would need partner APIs; none are integrated.
- **Data stays in one browser.** Use export/import to move it.
