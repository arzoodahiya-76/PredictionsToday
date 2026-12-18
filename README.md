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