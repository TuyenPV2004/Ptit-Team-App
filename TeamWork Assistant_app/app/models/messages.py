from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.services.database import Base


class Message(Base):
    __tablename__ = "messages"

    message_id = Column(Integer, primary_key=True, index=True)
    content = Column(String)
    # sender_id = Column(Integer, ForeignKey("users.user_id"))
    group_id = Column(Integer, ForeignKey("groups.group_id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    # sender = relationship("User", back_populates="messages")
    group = relationship("Group", back_populates="messages")
