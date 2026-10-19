import type { HealthStatus } from "../types/health";

async function getReadiness(signal?: AbortSignal): Promise<HealthStatus> {
  const response = await fetch("/api/ready", { signal });

  if (!response.ok) {
    throw new Error("The API is not ready");
  }

  return response.json() as Promise<HealthStatus>;
}

export const healthService = {
  getReadiness,
};
