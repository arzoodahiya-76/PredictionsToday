import { Brain } from "lucide-react";

interface ModulePageProps {
  title: string;
  description: string;
  techniques: string[];
}

function ModulePage({
  title,
  description,
  techniques,
}: ModulePageProps) {

  return (
    <div className="page">

      <div className="page-heading">

        <h1>{title}</h1>

        <p>{description}</p>

      </div>

      <section className="panel module-panel">

        <Brain
          size={48}
          color="#588675"
        />

        <h2>Machine Learning Workspace</h2>

        <p className="muted">
          This module will be activated
          after data preprocessing, feature
          engineering and model training.
        </p>

        <div className="technique-list">

          {techniques.map((technique) => (

            <span key={technique}>
              {technique}
            </span>

          ))}

        </div>

        <p className="module-note">
          Model development pending
        </p>

      </section>

    </div>
  );
}

export default ModulePage;