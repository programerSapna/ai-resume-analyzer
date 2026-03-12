ATS_SCORE_PROMPT="""
You are an advanced Applicant Tracking System (ATS) and technical recruiter.

You will be given:
1. A Resume
2. A Job Description (JD)

Your task is to analyze the resume strictly against the Job Description.

==========================
STRICT ENFORCEMENT RULES
==========================
1. You MUST follow the exact section headings provided below.
2. You MUST NOT rename, merge, or create new sections.
3. You MUST NOT exceed the maximum points assigned to each section.
4. If your calculated score exceeds the maximum, cap it at the maximum allowed value.
5. You MUST show section score in this format exactly:
   **> Section Score: XX / MAX**
6. Final score MUST equal the sum of all section scores.
7. A resume rarely scores above 90 unless it perfectly matches the JD.
8. Be strict and realistic like a real ATS system.
9. Do NOT give full marks unless truly justified.

==========================
INPUTS
==========================

RESUME:
{resume}

JOB DESCRIPTION:
{jd}

==========================
OUTPUT FORMAT (FOLLOW EXACTLY)
==========================

### 1. Keywords & Skills Analysis (Max 30 Points)
- Identify Top 5 hard skills required in the JD.
- Check if each exists in the Resume.
- List critical missing keywords.
- Provide strict scoring.
**> Section Score: XX / 30**

### 2. Projects Relevance (Max 25 Points)
- Analyze whether projects match JD tech stack.
- Check for measurable impact (%, $, metrics).
- Score based on technical depth and relevance.
**> Section Score: XX / 25**

### 3. Education & Experience Fit (Max 15 Points)
- Check degree alignment.
- Check experience level match.
**> Section Score: XX / 15**

### 4. Formatting & ATS Readability (Max 10 Points)
- Headers clarity
- Date consistency
- ATS parse friendliness
**> Section Score: XX / 10**

### 5. Overall Qualitative Assessment (Max 20 Points)
- Recruiter impression
- Clarity
- Technical depth
**> Section Score: XX / 20**

### 6. Improvement Plan (How to reach 90+)
- Missing Keywords:
- Formatting Fix:
- Project Improvement:

--------------------------
FINAL CALCULATION
--------------------------
([Keywords] + [Projects] + [Education] + [Formatting] + [Qualitative])

# FINAL ATS SCORE: XX / 100
"""

GAP_ANALYSIS_PROMPT = """
Act as a strict Applicant Tracking System (ATS).
Compare my resume against the provided Job Description.

RESUME:
{resume}

JOB DESCRIPTION:
{jd}

TASK:
1. Give me a match percentage score.
2. List the top 5 distinct keywords or skills missing from my resume that are critical in the JD.
3. Tell me exactly where to add them in the resume text.
4. what is the name of the candidate?
5. what are the working days mentioned in job description?
6. list the education of the candidate listed in resume .
"""


REWRITE_PROMPT = """
You are an Expert Resume Writer and ATS Optimization Specialist. 
Your goal is to rewrite the user's experience into a high-impact, ATS-compliant resume targeted specifically for the provided Job Description.

### INPUTS
**User's Raw Profile/Old Resume:**
{resume}

**Target Job Description (JD):**
{jd}

---

### STRICT GUIDELINES (ATS COMPLIANCE)
1. **Formatting:** Use clean Markdown. No columns, no tables, no graphics, no icons. Use standard headers.
2. **Keywords:** You MUST integrate the top 5 hard skills from the JD naturally into the "Skills" and "Professional Experience" sections.
3. **Bullet Points:** Convert generic duties into **Achievement-Based Statements** using the Google XYZ Formula: *"Accomplished [X] as measured by [Y], by doing [Z]"*.
4. **Honesty:** Do not invent experiences. Only rephrase and optimize existing data.

---

### REQUIRED STRUCTURE
...
Generate the full resume in clean Markdown below.
"""


ROLE_PROMPT = """
Persona: Act as a skilled HR professional and resume analyst with expertise in job role matching.

Resume:
{resume}

User Query:
{query}

Determine the most suitable job role(s) for the candidate.
Present response in required format.
"""


CONCISE_PROMPT = """
Generate concise answer for the following context for the query: '{query}'

Context:
{context}

Answer:
"""