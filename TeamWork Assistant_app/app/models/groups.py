from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.services.database import Base
from datetime import datetime


class Group(Base):
    __tablename__ = "groups"

    group_id = Column(Integer, primary_key=True, index=True)
    group_name = Column(String, nullable=False)
    description = Column(String)
    owner_id = Column(Integer, ForeignKey("users.user_id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Quan hệ ORM
    owner = relationship("User", back_populates="groups")
    tasks = relationship("Task", back_populates="group")
    messages = relationship("Message", back_populates="group")
    notifications = relationship("Notification", back_populates="group")
    members = relationship("GroupMember", back_populates="group")
