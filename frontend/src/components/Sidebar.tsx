import { NavLink } from "react-router-dom";

import {
  LayoutDashboard,
  ChartColumn,
  TrendingUp,
  Package,
  Users,
  Truck,
  Star,
  Activity,
  Brain,
  ScanSearch,
  Database,
  ShieldCheck,
} from "lucide-react";

function Sidebar() {
  return (
    <aside className="sidebar">

      <div className="brand">
        <ChartColumn size={28} />

        <div>
          <h2>PredictionsToday</h2>
          <p>Commerce Intelligence</p>
        </div>
      </div>

      <nav className="navigation">

        <p className="nav-heading">WORKSPACE</p>

        <NavLink to="/" end>
          <LayoutDashboard size={18} />
          Overview
        </NavLink>

        <NavLink to="/sales">
          <ChartColumn size={18} />
          Sales Analytics
        </NavLink>

        <NavLink to="/forecasting">
          <TrendingUp size={18} />
          Forecasting
        </NavLink>

        <NavLink to="/demand">
          <Package size={18} />
          Product Demand
        </NavLink>

        <NavLink to="/customers">
          <Users size={18} />
          Customers
        </NavLink>

        <NavLink to="/delivery">
          <Truck size={18} />
          Delivery Analytics
        </NavLink>

        <NavLink to="/satisfaction">
          <Star size={18} />
          Satisfaction
        </NavLink>

        <p className="nav-heading">
          MACHINE LEARNING
        </p>

        <NavLink to="/anomalies">
          <Activity size={18} />
          Anomaly Detection
        </NavLink>

        <NavLink to="/models">
          <Brain size={18} />
          Model Performance
        </NavLink>

        <NavLink to="/explainability">
          <ScanSearch size={18} />
          Explainable AI
        </NavLink>

        <p className="nav-heading">
          DATA MANAGEMENT
        </p>

        <NavLink to="/datasets">
          <Database size={18} />
          Dataset Explorer
        </NavLink>

        <NavLink to="/quality">
          <ShieldCheck size={18} />
          Data Quality
        </NavLink>

      </nav>

      <div className="sidebar-footer">
        <p>PredictionsToday</p>
        <span>Version 0.1.0</span>
      </div>

    </aside>
  );
}

export default Sidebar;