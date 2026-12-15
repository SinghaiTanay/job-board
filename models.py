from database import Base
from sqlalchemy import Column, Integer, String, Float, DateTime

class Jobs(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    description = Column(String)
    company = Column(String)
    location = Column(String)
    salary = Column(Float, nullable=True)
    job_type = Column(String)
    job_posting_url = Column(String)
    last_date = Column(DateTime, nullable=False)