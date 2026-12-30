
import asyncio
import logging
import uuid
from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    UploadFile,
    File,
    Form,
    HTTPException,
    Request
)
from fastapi.responses import JSONResponse

from config import (
    APP_NAME,
    MAX_FILE_SIZE,
    MAX_RESUME_TOKENS,
    MAX_BATCH_SIZE
)

from analyzer import analyze_resume


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger("resume_analyzer")

batch_semaphore = asyncio.Semaphore(2)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Resume Analyzer API started")
    yield
    logger.info("Resume Analyzer API stopped")


app = FastAPI(
    title=APP_NAME,
    description="AI Resume Analyzer API",
    version="1.0.0",
    lifespan=lifespan
)


@app.middleware("http")
async def request_logging(request: Request, call_next):

    request_id = str(uuid.uuid4())
    request.state.request_id = request_id

    logger.info(
        "Request started id=%s method=%s path=%s",
        request_id,
        request.method,
        request.url.path
    )

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id

    logger.info(
        "Request completed id=%s status=%s",
        request_id,
        response.status_code
    )

    return response


@app.exception_handler(HTTPException)
async def http_error_handler(request: Request, exc: HTTPException):

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "request_id": getattr(
                request.state,
                "request_id",
                "unknown"
            )
        }
    )


@app.get("/")
async def home():

    return {
        "message": "Welcome to AI Resume Analyzer API",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health")
async def health():

    return {
        "status": "healthy",
        "service": APP_NAME
    }


async def read_resume(file: UploadFile):

    if not file.filename.lower().endswith(".txt"):
        raise HTTPException(
            status_code=415,
            detail="Only TXT resume files are supported"
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Resume file exceeds the maximum file size"
        )

    try:
        return content.decode("utf-8")

    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Resume must use UTF-8 encoding"
        )


def validate_resume_length(text):

    estimated_tokens = max(1, len(text) // 4)

    if estimated_tokens > MAX_RESUME_TOKENS:
        raise HTTPException(
            status_code=413,
            detail="Resume exceeds the maximum estimated token limit"
        )


async def execute_analysis(
    resume_text,
    job_description,
    failure=None
):

    for attempt in range(2):

        try:

            async def run_analyzer():

                if failure == "timeout":
                    await asyncio.sleep(3)

                if failure == "rate_limit":
                    raise RuntimeError("rate_limit")

                if failure == "invalid_json":
                    raise ValueError("invalid_json")

                return await asyncio.to_thread(
                    analyze_resume,
                    resume_text,
                    job_description
                )

            result = await asyncio.wait_for(
                run_analyzer(),
                timeout=2
            )

            return result

        except asyncio.TimeoutError:

            logger.warning(
                "Timeout. Attempt %s",
                attempt + 1
            )

            if attempt == 1:
                raise HTTPException(
                    status_code=503,
                    detail="Analyzer timed out. Please try again."
                )

        except RuntimeError:

            logger.warning(
                "Rate limit. Attempt %s",
                attempt + 1
            )

            if attempt == 1:
                raise HTTPException(
                    status_code=503,
                    detail="Service temporarily unavailable."
                )

        except ValueError:

            logger.warning(
                "Invalid output. Attempt %s",
                attempt + 1
            )

            if attempt == 1:
                raise HTTPException(
                    status_code=502,
                    detail="Analyzer returned invalid structured data."
                )

    raise HTTPException(
        status_code=503,
        detail="Analysis service unavailable."
    )


@app.post("/analyze")
async def analyze(
    file: UploadFile = File(None),
    resume_text: str = Form(None),
    job_description: str = Form(...),
    failure: str = Form(None)
):

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty"
        )

    if file is not None and resume_text:
        raise HTTPException(
            status_code=400,
            detail="Provide either a file or resume text, not both"
        )

    if file is not None:
        text = await read_resume(file)
    else:
        text = resume_text

    if not text or not text.strip():
        raise HTTPException(
            status_code=400,
            detail="Please upload a resume or provide resume text"
        )

    validate_resume_length(text)

    result = await execute_analysis(
        text,
        job_description,
        failure
    )

    return result


@app.post("/analyze-batch")
async def analyze_batch(
    files: list[UploadFile] = File(...),
    job_description: str = Form(...)
):

    if not files:
        raise HTTPException(
            status_code=400,
            detail="Upload at least one resume"
        )

    if len(files) > MAX_BATCH_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum {MAX_BATCH_SIZE} resumes allowed"
        )

    if not job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be empty"
        )

    async def process_file(file):

        async with batch_semaphore:

            try:

                text = await read_resume(file)

                if not text.strip():
                    raise HTTPException(
                        status_code=400,
                        detail="Empty resume file"
                    )

                validate_resume_length(text)

                return await execute_analysis(
                    text,
                    job_description
                )

            except HTTPException as error:

                return {
                    "filename": file.filename,
                    "error": error.detail,
                    "status_code": error.status_code
                }

    results = await asyncio.gather(
        *[process_file(file) for file in files]
    )

    return {
        "total_resumes": len(results),
        "results": results
    }

