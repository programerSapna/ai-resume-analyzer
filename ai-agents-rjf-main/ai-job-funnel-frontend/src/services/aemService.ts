import { ENV } from "../config/env";

export async function fetchAEMContent<T>(path: string): Promise<T> {
  const response = await fetch(`${ENV.AEM_BASE_URL}/${path}.json`);

  if (!response.ok) {
    throw new Error("Failed to load AEM content");
  }

  return response.json();
}
