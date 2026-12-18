import { useEffect, useState } from "react";

import { Database } from "lucide-react";

import {
  getDatasets,
  getDatasetProfile,
} from "../api/datasetApi";

import type {
  Dataset,
  ProfileResponse,
} from "../types/dataset";

import StatCard from "../components/StatCard";

function DatasetExplorer() {

  const [datasets, setDatasets] =
    useState<Dataset[]>([]);

  const [selected, setSelected] =
    useState<ProfileResponse | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [profileLoading, setProfileLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  useEffect(() => {

    getDatasets()

      .then((data) => {
        setDatasets(data.datasets);
      })

      .catch(() => {
        setError("Unable to load datasets.");
      })

      .finally(() => {
        setLoading(false);
      });

  }, []);

  async function openProfile(name: string) {

    setError("");
    setSelected(null);
    setProfileLoading(true);

    try {

      const data = await getDatasetProfile(name);

      setSelected(data);

    } catch {

      setError("Unable to load dataset profile.");

    } finally {

      setProfileLoading(false);

    }
  }

  return (
    <div className="page">

      <div className="page-heading">

        <h1>Dataset Explorer</h1>

        <p>
          Inspect the nine interconnected
          Olist datasets.
        </p>

      </div>

      {loading && (
        <p>Loading datasets...</p>
      )}

      {error && (
        <p className="error-message">
          {error}
        </p>
      )}

      <div className="dataset-grid">

        {datasets.map((dataset) => (

          <div
            className="dataset-card"
            key={dataset.name}
          >

            <Database
              size={26}
              color="#588675"
            />

            <h3>
              {dataset.name.replaceAll("_", " ")}
            </h3>

            <p className="filename">
              {dataset.filename}
            </p>

            <p>
              Size: {dataset.file_size_mb ?? "—"} MiB
            </p>

            <p>
              {dataset.available
                ? "Available"
                : "File missing"}
            </p>

            <button
              className="primary-button"
              disabled={
                !dataset.available || profileLoading
              }
              onClick={() =>
                openProfile(dataset.name)
              }
            >
              View Profile
            </button>

          </div>

        ))}

      </div>

      {profileLoading && (
        <p className="message">
          Loading dataset profile...
        </p>
      )}

      {selected && (

        <section className="panel">

          <div className="panel-heading">

            <h2>
              {selected.dataset} — Dataset Profile
            </h2>

            <p>
              Structural and statistical information
            </p>

          </div>

          <div className="stats-grid">

            <StatCard
              title="Rows"
              value={
                selected.profile.rows.toLocaleString()
              }
              description="Total records"
            />

            <StatCard
              title="Columns"
              value={selected.profile.columns}
              description="Dataset attributes"
            />

            <StatCard
              title="Missing Values"
              value={
                selected.profile.missing_percentage + "%"
              }
              description="Percentage of missing cells"
            />

            <StatCard
              title="Duplicates"
              value={selected.profile.duplicate_rows}
              description="Repeated complete rows"
            />

          </div>

          <div className="table-wrapper">

            <table>

              <thead>

                <tr>
                  <th>Column Name</th>
                  <th>Data Type</th>
                  <th>Missing Values</th>
                </tr>

              </thead>

              <tbody>

                {selected.profile.column_names.map(
                  (column) => (

                    <tr key={column}>

                      <td>{column}</td>

                      <td>
                        {
                          selected.profile
                            .data_types[column]
                        }
                      </td>

                      <td>
                        {
                          selected.profile
                            .missing_values_by_column[column]
                        }
                      </td>

                    </tr>

                  )
                )}

              </tbody>

            </table>

          </div>

        </section>

      )}

    </div>
  );
}

export default DatasetExplorer;