import requests

URL = "http://127.0.0.1:8000/analyze"

job_description = """
Python Java SQL React FastAPI Machine Learning
"""

resume = """
Vishwa V
Python Java SQL
Computer Science Engineer
"""


def test_failure(name, data, expected_status, files=None):

    response = requests.post(
        URL,
        data=data,
        files=files,
        timeout=15
    )

    print("\nTest:", name)
    print("Expected:", expected_status)
    print("Actual:", response.status_code)
    print("Response:", response.json())

    assert response.status_code == expected_status

    print("PASS")


test_failure(
    "Empty resume",
    {"resume_text": "", "job_description": job_description},
    400
)

test_failure(
    "Missing job description",
    {"resume_text": resume, "job_description": ""},
    400
)

test_failure(
    "Unsupported file type",
    {"job_description": job_description},
    415,
    {"file": ("resume.pdf", b"sample content", "application/pdf")}
)

test_failure(
    "Resume exceeds word limit",
    {
        "resume_text": "Python " * 5001,
        "job_description": job_description
    },
    413
)

test_failure(
    "LLM timeout simulation",
    {
        "resume_text": resume,
        "job_description": job_description,
        "failure": "timeout"
    },
    503
)

print("\nAll failure tests completed.")
