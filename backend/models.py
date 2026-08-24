from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from datetime import datetime
from .database import Base

class Meeting(Base):
    __tablename__ = "meetings"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True)
    file_size = Column(Integer, default=0)
    transcript = Column(Text, default="")
    summary = Column(Text, default="")
    key_decisions = Column(JSON, default=list)
    action_items = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
