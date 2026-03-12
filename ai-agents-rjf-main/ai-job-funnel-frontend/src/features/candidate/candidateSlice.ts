import { createSlice } from "@reduxjs/toolkit"; 
import type {  PayloadAction } from "@reduxjs/toolkit";
import { runJobRoleAgent } from "./candidateThunks";
import type { CandidateProfile, JobRole } from "../../types/agent";

interface CandidateState {
  profile: CandidateProfile | null;
  roles: JobRole[];
  status: "idle" | "loading" | "success" | "error";
}

const initialState: CandidateState = {
  profile: null,
  roles: [],
  status: "idle"
};

const candidateSlice = createSlice({
  name: "candidate",
  initialState,
  reducers: {
    setCandidateProfile(state, action: PayloadAction<CandidateProfile>) {
      state.profile = action.payload;
    }
  },
  extraReducers: builder => {
    builder
      .addCase(runJobRoleAgent.pending, state => {
        state.status = "loading";
      })
      .addCase(runJobRoleAgent.fulfilled, (state, action) => {
        state.status = "success";
        state.roles = action.payload;

      console.log('action.payload', action.payload);

      })
      .addCase(runJobRoleAgent.rejected, state => {
        state.status = "error";
      });
  }
});

export const { setCandidateProfile } = candidateSlice.actions;
export default candidateSlice.reducer;
