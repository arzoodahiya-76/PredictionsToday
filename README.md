# PredictionsToday

### Machine Learning Powered Predictive Commerce Intelligence

PredictionsToday is an end-to-end machine learning platform designed to transform historical e-commerce data into actionable predictive insights through data engineering, statistical analysis, machine learning and explainable AI.

## Dataset

Brazilian E-Commerce Public Dataset by Olist, available on Kaggle.

https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

The dataset contains approximately 100,000 historical orders from 2016–2018, distributed across nine interconnected CSV files.

The original dataset is licensed under CC BY-NC-SA 4.0. This project is intended for educational and non-commercial use.

## Planned Machine Learning Modules

- Sales forecasting
- Product demand prediction
- Customer segmentation
- Late delivery prediction
- Delivery duration estimation
- Customer satisfaction prediction
- Sales anomaly detection
- Explainable AI and experiment tracking

## Technology Stack

- Python
- Pandas and NumPy
- Matplotlib and Seaborn
- Scikit-learn and XGBoost
- SHAP
- MLflow
- FastAPI
- PostgreSQL
- React and TypeScript
- Docker
- Git and GitHub

## Phase 1 — Foundation and Data Ingestion

- Modular Python application architecture
- Environment-based configuration
- CSV ingestion pipelines
- Dataset schema validation
- Missing-value and duplicate-record analysis
- Automated data quality reports
- REST API endpoints for dataset inspection
- Jupyter-based initial data exploration
- Automated testing using Pytest

## Local Setup

Create a Python 3.12 virtual environment and activate it.

Install dependencies:

`python -m pip install -r requirements-lock.txt`

Create the environment configuration:

`cp .env.example .env`

Download the original Olist dataset and place all nine CSV files inside `data/raw/`.

Run data validation:

`python -m pipelines.run_validation`

Start the application:

`python -m uvicorn backend.main:app --reload`

API documentation:

`http://127.0.0.1:8000/docs`

Run automated tests:

`python -m pytest -v`

## Data Limitations

The dataset represents historical Brazilian e-commerce activity, not current market conditions. Model evaluation will use appropriately separated historical training and testing periods.

Raw datasets are not included in the Git repository.

## Project Status

Under active development.
## PostgreSQL and Data Engineering

PredictionsToday successfully imports 1,550,922
historical Olist records into nine PostgreSQL tables.

### Technical Implementations

- Relational database design with primary keys,
  foreign keys, composite keys, constraints and indexes.
- Chunk-based ETL processing using Pandas.
- PostgreSQL bulk loading through Psycopg COPY.
- SQLAlchemy connection pooling and transactions.
- Source-to-database row-count reconciliation.
- Database-backed REST APIs using FastAPI.
- Advanced SQL analytics using JOINs, CTEs,
  conditional aggregations and date functions.
- PostgreSQL-powered React analytics dashboard.
- Three-container Docker Compose architecture.
- Persistent database storage using named volumes.

### Database Verification

All nine imported tables passed source-to-target
row-count verification.

### Docker Commands

Start the application:

    docker compose up -d

Verify database records:

    docker compose exec backend python -m pipelines.verify_database

Stop the application:

    docker compose down


## ML Prediction Module

PredictionsToday is an end-to-end machine learning
and e-commerce analytics platform built using historical
Brazilian e-commerce data from the Olist dataset.

### Implemented

- PostgreSQL database containing 1,550,922 records
  across nine relational tables.
- Transactional ETL and database verification.
- Exploratory data analysis and data visualisation.
- Chronological training, validation and testing splits.
- Logistic Regression, Random Forest and XGBoost.
- Class imbalance handling and threshold optimisation.
- Validation-based model selection.
- SHAP sample-based feature explanations.
- MLflow experiment tracking.
- FastAPI prediction endpoints.
- React TypeScript delivery prediction dashboard.
- Docker Compose orchestration.

### Prediction endpoints

GET /api/ml/report

POST /api/ml/predict

### Train and evaluate models

    docker compose exec backend python -m pipelines.delivery_features

    docker compose exec backend python -m machine_learning.train_late_delivery

    docker compose exec backend python -m machine_learning.compare_late_delivery

    docker compose exec backend python -m machine_learning.finalize_model

Restart the backend after replacing the trained model.

### Limitations

The delivery classifier is a historical demonstration,
trained on eligible delivered orders. Its scores are
not calibrated probabilities. Performance may change
on newer data and requires further prospective validation.

### Future enhancements

- Sales forecasting
- Customer segmentation
- Customer satisfaction prediction
- Advanced model monitoring
- Probability calibration

