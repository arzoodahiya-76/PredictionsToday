import type {
  HealthResponse,
  DatasetList,
  ProfileResponse,
  ValidationReport,
  OrderTrend,
  CommerceSummary,
} from "../types/dataset";

export async function getHealth(): Promise<HealthResponse> {

  const response = await fetch("/api/health");

  if (!response.ok) {
    throw new Error("Unable to connect to backend");
  }

  return response.json();
}

export async function getDatasets(): Promise<DatasetList> {

  const response = await fetch("/api/datasets");

  if (!response.ok) {
    throw new Error("Unable to load datasets");
  }

  return response.json();
}

export async function getDatasetProfile(
  name: string
): Promise<ProfileResponse> {

  const response = await fetch(
    `/api/datasets/${encodeURIComponent(name)}/profile`
  );

  if (!response.ok) {
    throw new Error("Unable to load dataset profile");
  }

  return response.json();
}

export async function getValidationReport():
  Promise<ValidationReport> {

  const response = await fetch(
    "/api/datasets/validate"
  );

  if (!response.ok) {
    throw new Error("Unable to validate datasets");
  }

  return response.json();
}

export async function getOrderTrend():
  Promise<OrderTrend> {

  const response = await fetch(
    "/api/analytics/orders"
  );

  if (!response.ok) {
    throw new Error("Unable to load order analytics");
  }

  return response.json();
}

export async function getCommerceSummary():
  Promise<CommerceSummary> {

  const response = await fetch(
    "/api/analytics/summary"
  );

  if (!response.ok) {
    throw new Error("Unable to load commerce summary");
  }

  return response.json();
}
