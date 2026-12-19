import { useEffect, useState } from "react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import {
  getOrderTrend,
  getCommerceSummary,
} from "../api/datasetApi";

import type {
  OrderTrend,
  CommerceSummary,
} from "../types/dataset";

import StatCard from "../components/StatCard";


function SalesAnalytics() {

  const [data, setData] =
    useState<OrderTrend | null>(null);

  const [summary, setSummary] =
    useState<CommerceSummary | null>(null);

  const [error, setError] =
    useState("");

  const [summaryError, setSummaryError] =
    useState("");

  const [loading, setLoading] =
    useState(true);


  useEffect(() => {

    getOrderTrend()

      .then(setData)

      .catch(() => {
        setError("Unable to load order analytics.");
      })

      .finally(() => {
        setLoading(false);
      });

    getCommerceSummary()

      .then(setSummary)

      .catch(() => {
        setSummaryError(
          "Unable to load commerce summary."
        );
      });

  }, []);


  const peakMonth = data?.monthly_orders.reduce(

    (highest, current) =>

      current.orders > highest.orders
        ? current
        : highest,

    {
      month: "—",
      orders: 0
    }
  );


  function formatCurrency(value: string) {

    return Number(value).toLocaleString(
      "en-US",
      {
        style: "currency",
        currency: "BRL"
      }
    );
  }


  return (

    <div className="page">

      <div className="page-heading">

        <h1>Sales Analytics</h1>

        <p>
          Historical commerce intelligence
          powered by PostgreSQL.
        </p>

      </div>


      {loading && (
        <p className="message">
          Loading order analytics...
        </p>
      )}


      {error && (
        <p className="error-message">
          {error}
        </p>
      )}


      {summaryError && (
        <p className="error-message">
          {summaryError}
        </p>
      )}


      <div className="stats-grid">

        <StatCard
          title="Total Orders"
          value={
            data?.total_orders.toLocaleString()
            ?? "—"
          }
          description="Historical order records"
        />

        <StatCard
          title="Delivered Orders"
          value={
            summary?.delivered_orders.toLocaleString()
            ?? "—"
          }
          description="Successfully delivered orders"
        />

        <StatCard
          title="Unique Customers"
          value={
            summary?.unique_customers.toLocaleString()
            ?? "—"
          }
          description="Distinct customer identities"
        />

        <StatCard
          title="Products"
          value={
            summary?.total_products.toLocaleString()
            ?? "—"
          }
          description="Product catalogue records"
        />

        <StatCard
          title="Sellers"
          value={
            summary?.total_sellers.toLocaleString()
            ?? "—"
          }
          description="Seller records in the dataset"
        />

        <StatCard
          title="Delivered Merchandise Value"
          value={
            summary
              ? formatCurrency(
                  summary.delivered_merchandise_value_brl
                )
              : "—"
          }
          description="Delivered order items, excluding freight"
        />

        <StatCard
          title="Peak Month"
          value={
            peakMonth?.month ?? "—"
          }
          description="Highest monthly order volume"
        />

        <StatCard
          title="Peak Monthly Orders"
          value={
            peakMonth?.orders.toLocaleString()
            ?? "—"
          }
          description="Orders recorded in the peak month"
        />

      </div>


      <section className="panel">

        <div className="panel-heading">

          <h2>Monthly Order Distribution</h2>

          <p>
            Historical order counts aggregated
            directly in PostgreSQL.
          </p>

        </div>


        {data && (

          <ResponsiveContainer
            width="100%"
            height={380}
          >

            <BarChart
              data={data.monthly_orders}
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

              <Bar
                dataKey="orders"
                fill="#588675"
                radius={[4, 4, 0, 0]}
              />

            </BarChart>

          </ResponsiveContainer>

        )}

      </section>


      <section className="panel">

        <h2>Historical Monthly Records</h2>

        <div className="table-wrapper">

          <table>

            <thead>

              <tr>
                <th>Month</th>
                <th>Number of Orders</th>
              </tr>

            </thead>

            <tbody>

              {data?.monthly_orders.map((item) => (

                <tr key={item.month}>

                  <td>{item.month}</td>

                  <td>
                    {item.orders.toLocaleString()}
                  </td>

                </tr>

              ))}

            </tbody>

          </table>

        </div>

      </section>

    </div>

  );
}

export default SalesAnalytics;
