# backend/src/models/conversation.py
from datetime import datetime
from typing import List, Optional

from sqlmodel import Field, Relationship, SQLModel

from .user import User
from .message import Message

class Conversation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship to the User model
    user: User = Relationship(back_populates="conversations")

    # Relationship to Message model
    messages: List["Message"] = Relationship(back_populates="conversation")

