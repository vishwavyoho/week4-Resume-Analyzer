import re

SKILLS = [
    "python",
    "java",
    "sql",
    "html",
    "css",
    "javascript",
    "react",
    "node.js",
    "fastapi",
    "machine learning",
    "deep learning",
    "data science",
    "pandas",
    "numpy",
    "tensorflow",
    "pytorch",
    "aws",
    "docker",
    "git",
    "communication"
]

ALIASES = {
    "python": ["python", "python programming"],
    "java": ["java", "java programming"],
    "sql": ["sql", "structured query language"],
    "html": ["html", "html5"],
    "css": ["css", "css3"],
    "javascript": ["javascript", "js"],
    "react": ["react", "react.js", "reactjs"],
    "node.js": ["node.js", "nodejs", "node js"],
    "fastapi": ["fastapi", "fast api"],
    "machine learning": [
        "machine learning",
        "ml",
        "machine-learning"
    ],
    "deep learning": [
        "deep learning",
        "dl",
        "deep-learning"
    ],
    "data science": ["data science"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch", "torch"],
    "aws": ["aws", "amazon web services"],
    "docker": ["docker"],
    "git": ["git", "github"],
    "communication": ["communication", "communication skills"]
}


def contains_term(text, term):

    pattern = r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])"

    return re.search(pattern, text.lower()) is not None


def extract_skills(text, improved=True):

    text = text.lower()
    found = []

    for skill in SKILLS:

        terms = ALIASES[skill] if improved else [skill]

        if any(contains_term(text, term) for term in terms):
            found.append(skill)

    return found


def extract_candidate_name(text):

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    if lines:
        first_line = lines[0]

        if (
            len(first_line.split()) <= 5
            and not re.search(r"@|https?://|\d", first_line)
        ):
            return first_line

    return "Not identified"


def analyze_resume(resume_text, job_description):

    required_skills = extract_skills(job_description)
    candidate_skills = extract_skills(resume_text)

    matched_skills = [
        skill for skill in required_skills
        if skill in candidate_skills
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in candidate_skills
    ]

    if required_skills:
        score = round(
            len(matched_skills) / len(required_skills) * 100
        )
    else:
        score = 0

    candidate_name = extract_candidate_name(resume_text)

    reasoning = (
        f"Matched {len(matched_skills)} out of "
        f"{len(required_skills)} identified job skills. "
        f"The resume received a score of {score}%."
    )

    input_tokens = max(
        1,
        (len(resume_text) + len(job_description)) // 4
    )

    output_tokens = max(1, len(reasoning) // 4)

    return {
        "candidate_name": candidate_name,
        "score": score,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "reasoning": reasoning,
        "token_usage": {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": input_tokens + output_tokens
        },
        "estimated_cost_usd": 0.0
    }
