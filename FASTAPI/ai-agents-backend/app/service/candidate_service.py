def evaluate_candidate(input_data: dict) -> dict:
    jd_text = input_data["job_description_upload"]["content"].lower()
    resume_text = input_data["resume_upload"]["parsed_text"].lower()

    score = 0

    required_skills = [
        "python",
        "machine learning",
        "tensorflow",
        "pytorch",
        "docker",
        "kubernetes"
    ]

    for skill in required_skills:
        if skill in resume_text and skill in jd_text:
            score += 15

    experience_match = "Strong" if "2020 - present" in resume_text else "Moderate"

    expected_salary = input_data["candidate_details"]["expected_salary"]
    salary_fit = "Within Budget" if expected_salary <= 150000 else "Over Budget"

    final_decision = "Selected" if score >= 60 and salary_fit == "Within Budget" else "Rejected"

    return {
        "full_name": f"{input_data['candidate_details']['first_name']} {input_data['candidate_details']['last_name']}",
        "skill_match_score": score,
        "experience_match": experience_match,
        "salary_fit": salary_fit,
        "final_decision": final_decision
    }
