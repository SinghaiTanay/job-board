from database import Base, engine
from sqlalchemy import Column, Integer, String, Float, DateTime

class Jobs(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String, index=True)
    company = Column(String, index=True)
    location = Column(String, index=True)
    salary = Column(Float, index=True, nullable=True)
    job_type = Column(String, index=True)
    job_posting_url = Column(String, index=True)
    last_date = Column(DateTime, index=True, nullable=False)