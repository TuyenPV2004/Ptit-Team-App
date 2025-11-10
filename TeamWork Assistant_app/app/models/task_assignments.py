from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.services.database import Base


class TaskAssignment(Base):
    __tablename__ = "task_assignments"

    assignment_id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.task_id"))
    assignee_id = Column(Integer, ForeignKey("users.user_id"))
    assigner_id = Column(Integer, ForeignKey("users.user_id"))

    task = relationship("Task", back_populates="assignments")
    assignee = relationship("User", foreign_keys=[assignee_id], back_populates="assigned_tasks")
    assigner = relationship("User", foreign_keys=[assigner_id], back_populates="assigned_by_me")
