# AI Resume Analyzer

## 1. Purpose

AI Resume Analyzer is a Python FastAPI application
that compares resumes with job descriptions.

It extracts candidate skills, identifies missing
skills, and calculates a resume matching score.

## 2. Architecture

The application contains:

- FastAPI: Handles API requests.
- Analyzer: Extracts and compares skills.
- Config: Loads environment settings.
- Pytest: Tests API functionality.
- Golden Dataset: Evaluates skill extraction.

## 3. Technologies

- Python
- FastAPI
- Uvicorn
- Pytest
- HTTPX
- Python Dotenv

## 4. Setup

Clone the repository:

git clone YOUR_GITHUB_REPOSITORY_URL

Navigate to the project:

cd Week4_Day5

Create virtual environment:

python -m venv venv

Activate:

.\venv\Scripts\Activate

Install dependencies:

pip install -r requirements.txt

## 5. Environment Configuration

Create a .env file using .env.example.

Example:

APP_NAME=AI Resume Analyzer
MAX_FILE_SIZE_MB=2
MAX_RESUME_TOKENS=5000
MAX_BATCH_SIZE=5

No external API key is required for the
current mock analyzer.

## 6. Run Application

uvicorn main:app --reload

Open:

http://127.0.0.1:8000/docs

## 7. API Endpoints

GET /health

POST /analyze

POST /analyze-batch

## 8. Example Request

curl -X POST "http://127.0.0.1:8000/analyze" ^
-F "resume_text=Vishwa V Python Java SQL React" ^
-F "job_description=Python Java SQL React developer"

## 9. Testing

Run tests:

pytest -v

Run coverage:

pytest --cov=main --cov=analyzer --cov-report=term-missing

Run evaluation:

python evaluate.py

## 10. Limitations

- Uses a rule-based mock analyzer.
- Does not use a real LLM.
- Skill extraction depends on the available vocabulary.
- Token usage is estimated.
- Estimated API cost is zero because no external
  AI service is called.
- Resume scoring does not guarantee job suitability.

## 11. Fairness Note

The application evaluates only the technical
skills identified in the resume and job description.

It should not be used as the sole basis for
employment decisions.

Human review is necessary to avoid unfair
decisions caused by missing information,
different resume formats, or vocabulary variations.

## 12. Conclusion

The project demonstrates FastAPI development,
automated testing, skill extraction evaluation,
error handling, and API documentation.

## Part 4 - Testing and Evaluation

- Added automated pytest tests.
- Added an 8-resume golden dataset.
- Implemented precision and recall evaluation.
- Improved skill extraction using aliases.
- Added test coverage reporting.
