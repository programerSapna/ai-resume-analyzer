import { useEffect, useState } from "react";
import { fetchAEMContent } from "../services/aemService";

export function useAEMContent<T>(path: string) {
  const [data, setData] = useState<T | null>(null);
      const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchAEMContent<T>(path)
      .then(setData)
      .catch(() => setError("Content unavailable"))
      .finally(() => setLoading(false));
  }, [path]);

  return { data, loading, error };
}
