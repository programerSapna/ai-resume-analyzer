export async function analyzeResume(formData) {
  const response = await fetch("http://localhost:8000/analyze", {
    method: "POST",
    body: formData   // ⚠️ No Content-Type header for FormData
  });

  if (!response.ok) {
    throw new Error("Failed to analyze resume");
  }
const data = await response.json();
    return data;
}