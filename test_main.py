from fastapi.testclient import TestClient
from unittest.mock import patch

from main import app


client = TestClient(app)


MOCK_RESULT = {
    "candidate_name": "Vishwa V",
    "score": 90,
    "matched_skills": ["python", "java", "sql"],
    "missing_skills": ["react"],
    "reasoning": "Most required skills matched.",
    "token_usage": {
        "input_tokens": 100,
        "output_tokens": 20,
        "total_tokens": 120
    },
    "estimated_cost_usd": 0.0
}


def test_analyze_success():

    with patch(
        "main.analyze_resume",
        return_value=MOCK_RESULT
    ) as mocked:

        response = client.post(
            "/analyze",
            data={
                "resume_text": "Vishwa V\nPython Java SQL",
                "job_description": "Python Java SQL React"
            }
        )

        assert response.status_code == 200
        assert response.json()["score"] == 90
        assert "python" in response.json()["matched_skills"]
        mocked.assert_called_once()


def test_invalid_json_then_success():

    with patch(
        "main.analyze_resume",
        side_effect=[
            ValueError("invalid_json"),
            MOCK_RESULT
        ]
    ) as mocked:

        response = client.post(
            "/analyze",
            data={
                "resume_text": "Vishwa V\nPython Java SQL",
                "job_description": "Python Java SQL React"
            }
        )

        assert response.status_code == 200
        assert response.json()["candidate_name"] == "Vishwa V"
        assert mocked.call_count == 2


def test_empty_file():

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Java SQL"
        },
        files={
            "file": ("resume.txt", b"", "text/plain")
        }
    )

    assert response.status_code == 400


def test_wrong_file_type():

    response = client.post(
        "/analyze",
        data={
            "job_description": "Python Java SQL"
        },
        files={
            "file": (
                "resume.pdf",
                b"sample resume",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 415


def test_health():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
