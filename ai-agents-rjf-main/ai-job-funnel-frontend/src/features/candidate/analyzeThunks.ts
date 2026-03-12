import { createAsyncThunk } from "@reduxjs/toolkit";
import { analyzeCandidate } from "../../services/analyze.service";

export const runAnalyze = createAsyncThunk(
  "analyze/runAnalyze",
  async (formData: FormData, { rejectWithValue }) => {
    try {
      const response = await analyzeCandidate(formData);
      return response;
    } catch (error: any) {
      return rejectWithValue(error.message);
    }
  }
);