
declare module './services/api' {
  export function fetchJobRoles(data: CandidatePayload): Promise<JobRoleRecommendation[]>;
}
