import logging
from contextlib import asynccontextmanager
from datetime import date, datetime, time
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException

from database import Base, engine, get_db
from models import Jobs
from schemas import JobCreate, JobListingsResponse, JobResponse, JobType

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    try:
        yield
    finally:
        engine.dispose()


app = FastAPI(lifespan=lifespan)
logger = logging.getLogger(__name__)
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


@app.exception_handler(StarletteHTTPException)
async def handle_http_exception(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content=jsonable_encoder({"detail": exc.detail}),
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_exception(request: Request, exc: RequestValidationError):
    errors = [
        {"loc": error["loc"], "msg": error["msg"], "type": error["type"]}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})


@app.exception_handler(SQLAlchemyError)
async def handle_database_exception(request: Request, exc: SQLAlchemyError):
    logger.error(
        "Database error while handling %s %s",
        request.method,
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "A database error occurred"},
    )


@app.exception_handler(Exception)
async def handle_unexpected_exception(request: Request, exc: Exception):
    logger.error(
        "Unhandled error while handling %s %s",
        request.method,
        request.url.path,
        exc_info=(type(exc), exc, exc.__traceback__),
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


def get_job_lists(db: Session) -> tuple[list[Jobs], list[Jobs]]:
    jobs = db.query(Jobs).all()
    today = date.today()
    return (
        [job for job in jobs if job.last_date.date() >= today],
        [job for job in jobs if job.last_date.date() < today],
    )


def save_job(job: JobCreate, db: Session) -> Jobs:
    db_job = Jobs(
        title=job.title,
        description=job.description,
        company=job.company,
        location=job.location,
        salary=job.salary,
        job_type=job.job_type,
        job_posting_url=str(job.job_posting_url),
        last_date=datetime.combine(job.last_date, time.min)
    )
    try:
        db.add(db_job)
        db.commit()
        db.refresh(db_job)
    except SQLAlchemyError:
        db.rollback()
        raise
    return db_job


@app.get("/health", include_in_schema=False)
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request, db: Annotated[Session, Depends(get_db)]):
    open_jobs, ended_jobs = get_job_lists(db)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "open_jobs": open_jobs,
            "ended_jobs": ended_jobs,
            "created": request.query_params.get("created") == "1",
        },
    )


@app.get("/api/jobs/", response_model=JobListingsResponse)
def list_jobs_api(db: Annotated[Session, Depends(get_db)]):
    open_jobs, ended_jobs = get_job_lists(db)
    return {"open": open_jobs, "ended": ended_jobs}


@app.get("/jobs/{job_id:int}", response_class=HTMLResponse)
def job_detail_page(
    request: Request,
    job_id: int,
    db: Annotated[Session, Depends(get_db)],
):
    job = db.query(Jobs).filter(Jobs.id == job_id).first()
    if job is None:
        raise StarletteHTTPException(status_code=404, detail="Job not found")
    return templates.TemplateResponse(
        request=request,
        name="job_detail.html",
        context={
            "job": job,
            "is_open": job.last_date.date() >= date.today(),
        },
    )


def render_job_form(
    request: Request,
    form_values: dict,
    field_errors: dict,
    status_code: int = 200,
):
    return templates.TemplateResponse(
        request=request,
        name="add_job.html",
        context={
            "job_types": [job_type.value for job_type in JobType],
            "form_values": form_values,
            "field_errors": field_errors,
        },
        status_code=status_code,
    )


@app.get("/jobs/new", response_class=HTMLResponse)
def new_job_page(request: Request):
    return render_job_form(request, {}, {})


@app.post("/jobs/new", response_class=HTMLResponse)
async def create_job_from_form(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
):
    async with request.form() as form:
        form_values = dict(form)
    if not form_values.get("salary"):
        form_values["salary"] = None

    try:
        job = JobCreate.model_validate(form_values)
    except ValidationError as exc:
        field_errors = {
            str(error["loc"][-1]): error["msg"]
            for error in exc.errors()
            if error["loc"]
        }
        return render_job_form(request, form_values, field_errors, status_code=422)

    save_job(job, db)
    return RedirectResponse(url="/?created=1", status_code=303)


@app.post("/jobs/", response_model=JobResponse)
def create_job(job: JobCreate, db: Annotated[Session, Depends(get_db)]):
    return save_job(job, db)