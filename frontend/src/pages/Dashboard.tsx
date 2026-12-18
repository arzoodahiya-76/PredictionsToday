import { useEffect, useState } from "react";

import { Link } from "react-router-dom";

import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import StatCard from "../components/StatCard";

import {
  getHealth,
  getOrderTrend,
} from "../api/datasetApi";

import type {
  HealthResponse,
  OrderTrend,
} from "../types/dataset";

function Dashboard() {

  const [health, setHealth] =
    useState<HealthResponse | null>(null);

  const [trend, setTrend] =
    useState<OrderTrend | null>(null);

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  useEffect(() => {

    async function loadDashboard() {

      try {

        const healthData = await getHealth();

        setHealth(healthData);

        const trendData = await getOrderTrend();

        setTrend(trendData);

      } catch {

        setError(
          "Unable to load all dashboard data. Check the backend."
        );

      } finally {

        setLoading(false);

      }
    }

    loadDashboard();

  }, []);

  return (
    <div className="page">

      <div className="page-heading">
        <h1>Commerce Overview</h1>

        <p>
          Understand the past.
          Predict what comes next.
        </p>
      </div>

      <section className="welcome-banner">

        <div>
          <p className="eyebrow">
            PREDICTIVE COMMERCE INTELLIGENCE
          </p>

          <h2>Intelligence begins with data.</h2>

          <p>
            Explore historical commerce performance,
            identify patterns and build meaningful
            machine learning predictions.
          </p>

          <Link
            to="/datasets"
            className="primary-button"
          >
            Explore datasets
          </Link>
        </div>

      </section>

      {loading && (
        <p className="message">
          Loading dashboard...
        </p>
      )}

      {error && (
        <p className="error-message">
          {error}
        </p>
      )}

      <div className="stats-grid">

        <StatCard
          title="Historical Orders"
          value={
            trend
              ? trend.total_orders.toLocaleString()
              : "—"
          }
          description="Orders in the dataset"
        />

        <StatCard
          title="Available Datasets"
          value={
            health?.available_datasets ?? "—"
          }
          description="Olist CSV files"
        />

        <StatCard
          title="Historical Period"
          value="2016–2018"
          description="Brazilian e-commerce"
        />

        <StatCard
          title="Trained Models"
          value="Pending"
          description="ML development phase"
        />

      </div>

      <section className="panel">

        <div className="panel-heading">
          <h2>Historical Order Volume</h2>

          <p>
            Monthly orders recorded in the Olist dataset
          </p>
        </div>

        {trend ? (

          <ResponsiveContainer
            width="100%"
            height={320}
          >

            <AreaChart
              data={trend.monthly_orders}
            >

              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
              />

              <XAxis
                dataKey="month"
                minTickGap={30}
              />

              <YAxis />

              <Tooltip />

              <Area
                type="monotone"
                dataKey="orders"
                stroke="#588675"
                fill="#DCE8DD"
                strokeWidth={2}
              />

            </AreaChart>

          </ResponsiveContainer>

        ) : (

          <p className="message">
            Order analytics unavailable.
          </p>

        )}

      </section>

      <div className="two-column-grid">

        <section className="panel">

          <h2>Data Pipeline</h2>

          <div className="status-row">
            <span>Backend connection</span>

            <span className="status-label">
              {health ? "Connected" : "Unavailable"}
            </span>
          </div>

          <div className="status-row">
            <span>Dataset availability</span>

            <span className="status-label">
              {health
                ? health.datasets_ready
                  ? "Ready"
                  : "Incomplete"
                : "Unknown"}
            </span>
          </div>

          <div className="status-row">
            <span>Model training</span>

            <span>Upcoming</span>
          </div>

        </section>

        <section className="panel">

          <h2>Predictive Intelligence</h2>

          <p className="muted">
            Forecasting, customer segmentation,
            delivery prediction and explainable AI
            will become available after model training.
          </p>

          <Link
            to="/models"
            className="text-link"
          >
            View model workspace
          </Link>

        </section>

      </div>

    </div>
  );
}

export default Dashboard;