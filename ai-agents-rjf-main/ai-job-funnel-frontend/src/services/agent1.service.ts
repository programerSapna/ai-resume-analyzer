import type { CandidateProfile, JobRole } from "../types/agent";

export const identifySuitableRoles = async (
  profile: CandidateProfile
): Promise<JobRole[]> => {
  // Simulate network delay
  await new Promise(res => setTimeout(res, 800));

  const response = await fetch("/mock/job-roles.json");
  const data = await response.json();

  // MUST return the roles array
  return data.recommendedRoles;
};
