import { forecastMonth } from "../ml/forecast.js";
import { formatCurrency } from "../utils/currency.js";

export default function ForecastCard({ expenses, bills, budget, month }) {
  const now = new Date();
  const current = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}`;
  if (month !== current) return null;
  const result = forecastMonth({ expenses, bills, budget, now });

  return (
    <section className="forecast-card card" aria-labelledby="forecast-title" aria-live="polite">
      <span className="eyebrow">Πρόβλεψη με μοντέλο</span>
      <h2 id="forecast-title">Πού θα κλείσει ο μήνας</h2>
      {!result.ready ? (
        <p>Χρειάζονται τουλάχιστον 3 έξοδα (εκτός παγίων) μετά τις 3 του μήνα, ή 5 από τον προηγούμενο μήνα.</p>
      ) : (
        <>
          <p className="forecast-total"><strong>{formatCurrency(result.predictedTotal)}</strong> από όριο {formatCurrency(budget)}</p>
          {result.daysLeft > 0 && <p>Πιθανότητα υπέρβασης: <strong>{Math.round(result.probability * 100)}%</strong></p>}
          <p>
            {result.predictedTotal <= budget
              ? "Με τον αναμενόμενο ρυθμό μένεις μέσα στο όριο."
              : result.daysLeft === 0
                ? "Ο μήνας κλείνει πάνω από το όριο."
                : `Μείωσε περίπου ${formatCurrency(result.dailyCut)} την ημέρα${result.topCategory ? `, ξεκινώντας από την κατηγορία «${result.topCategory}»` : ""}.`}
          </p>
          <small>Περιλαμβάνει πάγια {formatCurrency(result.fixed)}. Εκτίμηση από μοντέλο εκπαιδευμένο σε συνθετικά δεδομένα.</small>
        </>
      )}
    </section>
  );
}
