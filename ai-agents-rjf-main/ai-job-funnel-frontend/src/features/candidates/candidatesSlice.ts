
import type { PayloadAction } from "@reduxjs/toolkit"
import { createSlice } from "@reduxjs/toolkit";

export interface CandidateProfile {
  branch: string;
  skills: string[];
  interests: string;
  psychographics: string;
  
}
interface JobRole {
  role: string;
  reason: string;
  difficulty: "Easy" | "Medium" | "Hard";
  demand: "Low" | "Medium" | "High";
  // add any other properties you need
}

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
    },
    resetCandidateProfile(state) {
      state.profile = null;
    }
  }
});

export const {
  setCandidateProfile,
  resetCandidateProfile
} = candidateSlice.actions;

export default candidateSlice.reducer;
