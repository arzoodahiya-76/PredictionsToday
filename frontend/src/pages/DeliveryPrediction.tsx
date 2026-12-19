import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import "./DeliveryPrediction.css";

type Inputs = {
  purchase_month: number;
  purchase_weekday: number;
  purchase_hour: number;
  estimated_delivery_days: number;
  item_rows: number;
  seller_count: number;
  merchandise_value: number;
  freight_value: number;
  customer_state: string;
};

type Prediction = {
  model: string;
  classification: string;
  prediction: number;
  model_score: number;
  threshold: number;
};

type Report = {
  selected_model: string;

  selected_model_test: {
    precision: number;
    recall: number;
    f1: number;
    roc_auc: number;
    average_precision: number;
  };

  explainability: {
    sample_size: number;
    features: {
      feature: string;
      mean_abs_shap: number;
    }[];
  } | null;
};

type NumericKey = Exclude<keyof Inputs, "customer_state">;

const fields: {
  key: NumericKey;
  label: string;
  min: number;
  max?: number;
  step?: number;
}[] = [
  { key: "purchase_month", label: "Purchase month (1–12)", min: 1, max: 12 },
  { key: "purchase_weekday", label: "Weekday (0=Mon, 6=Sun)", min: 0, max: 6 },
  { key: "purchase_hour", label: "Purchase hour", min: 0, max: 23 },
  { key: "estimated_delivery_days", label: "Estimated delivery days", min: 0 },
  { key: "item_rows", label: "Number of items", min: 1 },
  { key: "seller_count", label: "Number of sellers", min: 1 },
  { key: "merchandise_value", label: "Merchandise value (BRL)", min: 0, step: 0.01 },
  { key: "freight_value", label: "Freight value (BRL)", min: 0, step: 0.01 },
];

const states = [
  "AC", "AL", "AP", "AM", "BA", "CE", "DF",
  "ES", "GO", "MA", "MT", "MS", "MG", "PA",
  "PB", "PR", "PE", "PI", "RJ", "RN", "RS",
  "RO", "RR", "SC", "SP", "SE", "TO"
];

export default function DeliveryPrediction() {

  const [form, setForm] = useState<Inputs>({
    purchase_month: 7,
    purchase_weekday: 2,
    purchase_hour: 14,
    estimated_delivery_days: 15,
    item_rows: 2,
    seller_count: 1,
    merchandise_value: 250,
    freight_value: 30,
    customer_state: "SP"
  });

  const [report, setReport] = useState<Report | null>(null);
  const [result, setResult] = useState<Prediction | null>(null);
  const [error, setError] = useState("");
  const [reportError, setReportError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {

    fetch("/api/ml/report")
      .then(response => {
        if (!response.ok) {
          throw new Error("Unable to load model report.");
        }
        return response.json();
      })
      .then(setReport)
      .catch(error => setReportError(error.message));

  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {

    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {

      const response = await fetch("/api/ml/predict", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify(form)
      });

      if (!response.ok) {
        throw new Error("Prediction failed. Check your input values and backend.");
      }

      const prediction = await response.json();

      setResult(prediction);

    } catch (error) {

      setError(
        error instanceof Error
          ? error.message
          : "Unable to generate prediction."
      );

    } finally {

      setLoading(false);

    }
  }

  return (

    <main className="delivery-page">

      <h1>Delivery Intelligence</h1>

      <p>
        Predict late-delivery risk using the trained
        historical e-commerce model.
      </p>

      <section className="delivery-panel">

        <h2>Predict delivery risk</h2>

        <form onSubmit={handleSubmit}>

          <div className="delivery-form">

            {fields.map(field => (

              <label key={field.key}>

                {field.label}

                <input
                  type="number"
                  required
                  min={field.min}
                  max={field.max}
                  step={field.step ?? 1}
                  value={form[field.key]}
                  onChange={event =>
                    setForm({
                      ...form,
                      [field.key]: Number(event.target.value)
                    })
                  }
                />

              </label>

            ))}

            <label>

              Customer state

              <select
                value={form.customer_state}
                onChange={event =>
                  setForm({
                    ...form,
                    customer_state: event.target.value
                  })
                }
              >

                {states.map(state => (
                  <option key={state} value={state}>
                    {state}
                  </option>
                ))}

              </select>

            </label>

          </div>

          <button
            className="delivery-button"
            disabled={loading}
            type="submit"
          >
            {loading ? "Predicting..." : "Generate prediction"}
          </button>

        </form>

        {error && <p role="alert">{error}</p>}

        {result && (

          <div
            className={
              result.prediction === 1
                ? "delivery-result late"
                : "delivery-result"
            }
          >

            <h2>{result.classification}</h2>

            <p>Model: {result.model}</p>

            <p>
              Model score: {result.model_score.toFixed(4)}
            </p>

            <p>
              Classification threshold: {result.threshold}
            </p>

            <small>
              Historical model estimate, not a guaranteed
              delivery outcome or calibrated probability.
            </small>

          </div>

        )}

      </section>

      {reportError && <p role="alert">{reportError}</p>}

      {report && (

        <section className="delivery-panel">

          <h2>Model Performance</h2>

          <p>Selected model: {report.selected_model}</p>

          <div className="delivery-metrics">

            {Object.entries(report.selected_model_test)
              .filter(([key]) =>
                ["precision", "recall", "f1", "roc_auc", "average_precision"]
                  .includes(key)
              )
              .map(([key, value]) => (

                <div className="delivery-metric" key={key}>
                  <span>{key.replaceAll("_", " ")}</span>
                  <strong>{Number(value).toFixed(4)}</strong>
                </div>

              ))}

          </div>

        </section>

      )}

      {report?.explainability && (

        <section className="delivery-panel">

          <h2>Explainable AI — SHAP</h2>

          <p>
            Most influential encoded features across
            {" "}{report.explainability.sample_size} validation samples.
          </p>

          {report.explainability.features.map(item => (

            <div className="delivery-feature" key={item.feature}>

              <span>{item.feature}</span>

              <strong>
                {item.mean_abs_shap.toFixed(4)}
              </strong>

            </div>

          ))}

        </section>

      )}

    </main>
  );
}
