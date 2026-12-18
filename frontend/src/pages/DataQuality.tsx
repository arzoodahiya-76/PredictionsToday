import { useState } from "react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ResponsiveContainer,
} from "recharts";

import {
  getValidationReport,
} from "../api/datasetApi";

import type {
  ValidationReport,
} from "../types/dataset";

import StatCard from "../components/StatCard";

function DataQuality() {

  const [report, setReport] =
    useState<ValidationReport | null>(null);

  const [loading, setLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  async function validateDatasets() {

    setLoading(true);
    setError("");

    try {

      const data = await getValidationReport();

      setReport(data);

    } catch {

      setError("Dataset validation failed.");

    } finally {

      setLoading(false);

    }
  }

  const chartData = report
    ? Object.entries(report.datasets)
        .filter(([, result]) => result.profile)
        .map(([name, result]) => ({
          name,
          missing:
            result.profile?.missing_percentage ?? 0,
        }))
    : [];

  return (
    <div className="page">

      <div className="page-heading">

        <h1>Data Quality</h1>

        <p>
          Assess dataset structure,
          missing values and duplicate records.
        </p>

      </div>

      <section className="panel">

        <h2>Dataset Validation</h2>

        <p className="muted">
          Run the validation pipeline across
          all nine datasets before preprocessing
          and model training.
        </p>

        <button
          className="primary-button"
          onClick={validateDatasets}
          disabled={loading}
        >
          {loading
            ? "Validating datasets..."
            : "Run Data Validation"}
        </button>

      </section>

      {error && (
        <p className="error-message">
          {error}
        </p>
      )}

      {report && (

        <>

          <div className="stats-grid">

            <StatCard
              title="Total Datasets"
              value={report.total_datasets}
              description="Expected source files"
            />

            <StatCard
              title="Valid Datasets"
              value={report.valid_datasets}
              description="Passed structural checks"
            />

            <StatCard
              title="Invalid Datasets"
              value={report.invalid_datasets}
              description="Require investigation"
            />

            <StatCard
              title="Validation Status"
              value={report.status.toUpperCase()}
              description="Structural validation result"
            />

          </div>

          <section className="panel">

            <h2>Missing Values by Dataset</h2>

            <ResponsiveContainer
              width="100%"
              height={320}
            >

              <BarChart data={chartData}>

                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                />

                <XAxis dataKey="name" />

                <YAxis unit="%" />

                <Tooltip />

                <Bar
                  dataKey="missing"
                  fill="#588675"
                  radius={[4, 4, 0, 0]}
                />

              </BarChart>

            </ResponsiveContainer>

          </section>

          <section className="panel">

            <h2>Validation Report</h2>

            <div className="table-wrapper">

              <table>

                <thead>

                  <tr>
                    <th>Dataset</th>
                    <th>Status</th>
                    <th>Rows</th>
                    <th>Missing %</th>
                    <th>Duplicates</th>
                  </tr>

                </thead>

                <tbody>

                  {Object.entries(
                    report.datasets
                  ).map(([name, result]) => (

                    <tr key={name}>

                      <td>{name}</td>

                      <td>{result.status}</td>

                      <td>
                        {result.profile?.rows ?? "—"}
                      </td>

                      <td>
                        {
                          result.profile
                            ?.missing_percentage ?? "—"
                        }
                      </td>

                      <td>
                        {
                          result.profile
                            ?.duplicate_rows ?? "—"
                        }
                      </td>

                    </tr>

                  ))}

                </tbody>

              </table>

            </div>

            {Object.entries(report.datasets)
              .filter(([, result]) => result.error)
              .map(([name, result]) => (
                <p
                  className="error-message"
                  key={name}
                >
                  {name}: {result.error}
                </p>
              ))}

          </section>

        </>

      )}

    </div>
  );
}

export default DataQuality;