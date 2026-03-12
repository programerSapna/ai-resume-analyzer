export interface CandidateProfile {
  branch: string;
  skills: string[];
  interests: string;
  psychographics: string;
  roles?: JobRole[];
}

export interface JobRole {
  role: string;
  reason: string;
  difficulty: "Easy" | "Medium" | "Hard";
  demand: "Low" | "Medium" | "High";
}
