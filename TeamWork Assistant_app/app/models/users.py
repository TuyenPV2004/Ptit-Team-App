from sqlalchemy import Boolean, Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.services.database import Base
from datetime import datetime


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String)
    account = Column(String, unique=True, index=True)
    password_hash = Column(String)
    avatar_url = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(Integer, ForeignKey("users.user_id"))
   

    # --- Quan hệ ORM ---
    groups = relationship("Group", back_populates="owner")
    tasks = relationship("Task", back_populates="creator")

    assigned_tasks = relationship(
        "TaskAssignment",
        foreign_keys="[TaskAssignment.assignee_id]",
        back_populates="assignee"
    )
    assigned_by_me = relationship(
        "TaskAssignment",
        foreign_keys="[TaskAssignment.assigner_id]",
        back_populates="assigner"
    )

    # messages = relationship("Message", back_populates="sender")
    notifications = relationship("Notification", back_populates="user")
