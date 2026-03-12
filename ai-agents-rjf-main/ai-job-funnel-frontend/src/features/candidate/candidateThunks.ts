import { createAsyncThunk } from "@reduxjs/toolkit";
import { identifySuitableRoles } from "../../services/agent1.service";
import type { CandidateProfile, JobRole } from "../../types/agent";

export const runJobRoleAgent = createAsyncThunk<
  JobRole[],
  CandidateProfile
>(
  "candidate/runJobRoleAgent",
  async (profile) => {
    // MUST return the Promise result
    // return await identifySuitableRoles(profile);
    const roles = await identifySuitableRoles(profile);

    console.log("🤖 AI Agent Response:", roles);
    return roles;

  }
);
