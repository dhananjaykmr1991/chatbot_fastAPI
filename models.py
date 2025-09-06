from sqlalchemy import Column, String, DateTime, func
from database import Base

class Thread(Base):
    __tablename__ = "threads"
    thread_id = Column(String, primary_key=True, index=True)
    created_at = Column(DateTime, server_default=func.now())
