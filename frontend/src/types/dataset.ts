export interface HealthResponse {
  status: string;
  application: string;
  version: string;
  environment: string;
  data_source: string;
  expected_datasets: number;
  available_datasets: number;
  datasets_ready: boolean;
}

export interface Dataset {
  name: string;
  filename: string;
  available: boolean;
  file_size_mb: number | null;
}

export interface DatasetList {
  total_datasets: number;
  datasets: Dataset[];
}

export interface DatasetProfile {
  rows: number;
  columns: number;
  column_names: string[];
  data_types: Record<string, string>;
  total_missing_values: number;
  missing_percentage: number;
  missing_values_by_column: Record<string, number>;
  duplicate_rows: number;
  memory_usage_mb: number;
}

export interface ProfileResponse {
  dataset: string;
  profile: DatasetProfile;
}

export interface ValidationResult {
  status: string;
  profile?: DatasetProfile;
  error?: string;
}

export interface ValidationReport {
  status: string;
  total_datasets: number;
  valid_datasets: number;
  invalid_datasets: number;
  datasets: Record<string, ValidationResult>;
}

export interface MonthlyOrder {
  month: string;
  orders: number;
}

export interface OrderTrend {
  total_orders: number;
  monthly_orders: MonthlyOrder[];
}

export interface CommerceSummary {
  total_orders: number;
  delivered_orders: number;
  unique_customers: number;
  total_products: number;
  total_sellers: number;
  delivered_merchandise_value_brl: string;
  delivered_freight_value_brl: string;
  currency: string;
}
