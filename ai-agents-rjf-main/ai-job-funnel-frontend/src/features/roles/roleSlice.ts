import { createSlice } from "@reduxjs/toolkit";
import { runJobRoleAgent } from "../candidate/candidateThunks";
import type { JobRole } from "../../types/agent";

export interface RolesState {
  data: JobRole[];
  status: "idle" | "loading" | "success" | "error";
  error?: string;
}

const initialState: RolesState = {
  data: [],
  status: "idle"
};

const rolesSlice = createSlice({
  name: "roles",
  initialState,
  reducers: {
    resetRoles: state => {
      console.log("♻️ rolesSlice: resetRoles");
      state.data = [];
      state.status = "idle";
      state.error = undefined;
    }
  },
  extraReducers: builder => {
    builder
      // ⏳ PENDING
      .addCase(runJobRoleAgent.pending, state => {
        console.log("⏳ rolesSlice → pending");
        state.status = "loading";
      })

      // ✅ FULFILLED
      .addCase(runJobRoleAgent.fulfilled, (state, action) => {
        console.log("✅ rolesSlice → fulfilled");
        console.log("📦 Payload:", action.payload);

        state.status = "success";
        state.data = action.payload;
      })

      // ❌ REJECTED
      .addCase(runJobRoleAgent.rejected, (state, action) => {
        console.error("❌ rolesSlice → rejected");
        console.error("Error:", action.error);

        state.status = "error";
        state.error = action.error.message ?? "Something went wrong";
      });
  }
});

export const { resetRoles } = rolesSlice.actions;
export default rolesSlice.reducer;
