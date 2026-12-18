import {
  CalendarDays,
  Database,
} from "lucide-react";

function Header() {
  return (
    <header className="header">

      <div>
        <p className="header-label">
          Predictive Intelligence Workspace
        </p>
      </div>

      <div className="header-right">

        <span>
          <Database size={16} />
          Olist E-Commerce
        </span>

        <span>
          <CalendarDays size={16} />
          2016–2018
        </span>

      </div>

    </header>
  );
}

export default Header;