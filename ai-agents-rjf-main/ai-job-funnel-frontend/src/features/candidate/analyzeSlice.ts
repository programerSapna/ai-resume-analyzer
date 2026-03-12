import { createSlice } from "@reduxjs/toolkit";
import { runAnalyze } from "./analyzeThunks";

interface AnalyzeState {
  data: any | null;
  status: "idle" | "loading" | "success" | "error";
  error: string | null;
}

const initialState: AnalyzeState = {
  data: null,
  status: "idle",
  error: null,
};

const analyzeSlice = createSlice({
  name: "analyze",
  initialState,
  reducers: {},

  extraReducers: (builder) => {
    builder

      .addCase(runAnalyze.pending, (state) => {
        state.status = "loading";
        state.error = null;
      })

      .addCase(runAnalyze.fulfilled, (state, action) => {
        state.status = "success";
        state.data = action.payload;
      })

      .addCase(runAnalyze.rejected, (state, action) => {
        state.status = "error";
        state.error = action.error.message || "Analyze failed";
      });
  },
});

export default analyzeSlice.reducer;