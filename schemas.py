from pydantic import AnyHttpUrl, BaseModel, Field, ConfigDict
from enum import Enum
from datetime import date
from typing import Optional

class JobType(str, Enum):
    full_time = "full-time"
    part_time = "part-time"
    contract = "contract"

class JobCreate(BaseModel):
    company: str = Field(..., description="The company offering the job")
    title: str = Field(..., description="The title of the job posting")
    description: str = Field(..., description="The description of the job posting")
    location: str = Field(..., description="The location of the job")
    salary: Optional[float] = Field(default=None, description="The salary offered for the job")
    job_type: JobType = Field(..., description="The type of job (e.g., full-time, part-time, contract)")
    job_posting_url: AnyHttpUrl = Field(..., description="The HTTP or HTTPS URL of the job posting")
    last_date: date = Field(..., description="The last date to apply for the job")

class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int = Field(..., description="The unique identifier of the job posting")
    company: str = Field(..., description="The company offering the job")
    title: str = Field(..., description="The title of the job posting")
    description: str = Field(..., description="The description of the job posting")
    location: str = Field(..., description="The location of the job")
    salary: Optional[float] = Field(default=None, description="The salary offered for the job")
    job_type: JobType = Field(..., description="The type of job (e.g., full-time, part-time, contract)")
    job_posting_url: str = Field(..., description="The URL of the job posting")
    last_date: date = Field(..., description="The last date to apply for the job")

class JobListingsResponse(BaseModel):
    open: list[JobResponse]
    ended: list[JobResponse]

