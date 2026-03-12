import axios from "axios";

const API_BASE = "http://localhost:8000";

export const analyzeCandidate = async (formData: FormData) => {
  const response = await axios.post(
    `${API_BASE}/analyze`,
    formData,
    {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    }
  );

  return response.data;
};