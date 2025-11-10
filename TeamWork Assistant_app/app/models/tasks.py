from sqlalchemy import Boolean, Column, Integer, String, ForeignKey, DateTime, Date
from sqlalchemy.orm import relationship
from app.services.database import Base
from datetime import datetime


class Task(Base):
    __tablename__ = "tasks"

    task_id = Column(Integer, primary_key=True, index=True)
    group_id = Column(Integer, ForeignKey("groups.group_id"))
    title = Column(String(150))
    description = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    deadline = Column(Date)
    status = Column(String, default="chưa bắt đầu")
    created_by = Column(Integer, ForeignKey("users.user_id"))

    # Quan hệ ORM
    creator = relationship("User", back_populates="tasks")
    group = relationship("Group", back_populates="tasks")
    assignments = relationship("TaskAssignment", back_populates="task")
