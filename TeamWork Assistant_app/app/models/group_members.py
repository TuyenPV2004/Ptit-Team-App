from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.services.database import Base


class GroupMember(Base):
    __tablename__ = "group_members"

    group_id = Column(Integer, ForeignKey("groups.group_id"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), primary_key=True)

    group = relationship("Group", back_populates="members")
    user = relationship("User")
