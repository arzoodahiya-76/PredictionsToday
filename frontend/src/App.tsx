import {
  BrowserRouter,
  Routes,
  Route,
} from "react-router-dom";

import Sidebar from "./components/Sidebar";
import Header from "./components/Header";
import ModulePage from "./components/ModulePage";

import Dashboard from "./pages/Dashboard";
import SalesAnalytics from "./pages/SalesAnalytics";
import DatasetExplorer from "./pages/DatasetExplorer";
import DataQuality from "./pages/DataQuality";

import "./App.css";

function App() {

  return (

    <BrowserRouter>

      <div className="app-layout">

        <Sidebar />

        <main className="main-content">

          <Header />

          <Routes>

            <Route
              path="/"
              element={<Dashboard />}
            />

            <Route
              path="/sales"
              element={<SalesAnalytics />}
            />

            <Route
              path="/datasets"
              element={<DatasetExplorer />}
            />

            <Route
              path="/quality"
              element={<DataQuality />}
            />

            <Route
              path="/forecasting"
              element={
                <ModulePage
                  title="Revenue Forecasting"
                  description="Predict revenue using historical commerce patterns."
                  techniques={[
                    "Time Series",
                    "Regression",
                    "XGBoost",
                  ]}
                />
              }
            />

            <Route
              path="/demand"
              element={
                <ModulePage
                  title="Product Demand"
                  description="Estimate demand across product categories."
                  techniques={[
                    "Feature Engineering",
                    "Random Forest",
                    "XGBoost",
                  ]}
                />
              }
            />

            <Route
              path="/customers"
              element={
                <ModulePage
                  title="Customer Intelligence"
                  description="Identify meaningful customer segments."
                  techniques={[
                    "RFM Analysis",
                    "K-Means",
                    "PCA",
                  ]}
                />
              }
            />

            <Route
              path="/delivery"
              element={
                <ModulePage
                  title="Delivery Analytics"
                  description="Predict delivery delays and delivery duration."
                  techniques={[
                    "Classification",
                    "Logistic Regression",
                    "Random Forest",
                  ]}
                />
              }
            />

            <Route
              path="/satisfaction"
              element={
                <ModulePage
                  title="Customer Satisfaction"
                  description="Understand factors influencing customer ratings."
                  techniques={[
                    "Classification",
                    "Feature Importance",
                    "XGBoost",
                  ]}
                />
              }
            />

            <Route
              path="/anomalies"
              element={
                <ModulePage
                  title="Anomaly Detection"
                  description="Identify unusual commercial activity."
                  techniques={[
                    "Isolation Forest",
                    "Outliers",
                    "Statistical Analysis",
                  ]}
                />
              }
            />

            <Route
              path="/models"
              element={
                <ModulePage
                  title="Model Performance"
                  description="Evaluate and compare trained machine learning models."
                  techniques={[
                    "MLflow",
                    "MAE",
                    "RMSE",
                    "Precision",
                    "Recall",
                    "F1 Score",
                  ]}
                />
              }
            />

            <Route
              path="/explainability"
              element={
                <ModulePage
                  title="Explainable AI"
                  description="Understand the reasoning behind model predictions."
                  techniques={[
                    "SHAP",
                    "Feature Importance",
                    "Model Interpretability",
                  ]}
                />
              }
            />

            <Route
              path="*"
              element={
                <div className="page">
                  <h1>Page not found</h1>
                </div>
              }
            />

          </Routes>

        </main>

      </div>

    </BrowserRouter>

  );
}

export default App;