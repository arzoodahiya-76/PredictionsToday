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

import { getOrderTrend } from "../api/datasetApi";

import type { OrderTrend } from "../types/dataset";

import StatCard from "../components/StatCard";

function SalesAnalytics() {

  const [data, setData] =
    useState<OrderTrend | null>(null);

  const [error, setError] =
    useState("");

  useEffect(() => {

    getOrderTrend()
      .then(setData)
      .catch(() => {
        setError("Unable to load order analytics.");
      });

  }, []);

  const peakMonth = data?.monthly_orders.reduce(
    (highest, current) =>
      current.orders > highest.orders
        ? current
        : highest,
    { month: "—", orders: 0 }
  );

  return (
    <div className="page">

      <div className="page-heading">

        <h1>Sales Analytics</h1>

        <p>
          Explore historical order activity
          and commercial trends.
        </p>

      </div>

      {error && (
        <p className="error-message">
          {error}
        </p>
      )}

      {!data && !error && (
        <p>Loading sales analytics...</p>
      )}

      <div className="stats-grid">

        <StatCard
          title="Total Orders"
          value={
            data?.total_orders.toLocaleString()
            ?? "—"
          }
          description="Historical order count"
        />

        <StatCard
          title="Peak Month"
          value={peakMonth?.month ?? "—"}
          description="Highest monthly order volume"
        />

        <StatCard
          title="Peak Orders"
          value={
            peakMonth?.orders.toLocaleString()
            ?? "—"
          }
          description="Orders in the peak month"
        />

        <StatCard
          title="Currency"
          value="BRL"
          description="Brazilian Real"
        />

      </div>

      <section className="panel">

        <h2>Monthly Order Distribution</h2>

        {data && (

          <ResponsiveContainer
            width="100%"
            height={380}
          >

            <BarChart data={data.monthly_orders}>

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

        <h2>Monthly Order Records</h2>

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