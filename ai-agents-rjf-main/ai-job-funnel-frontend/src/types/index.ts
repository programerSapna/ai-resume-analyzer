export interface CandidatePayload {
  branch: string;
  skills: string[];
  interests: string;
  psychographics: string;
}

export interface JobRoleRecommendation {
  role: string;
  final_score: number;
  entry_barrier: string;
  time_to_ready: string;
  why: string[];
}

export interface JobRoleResponse {
  candidate_id: string;
  recommended_roles: JobRoleRecommendation[];
}
