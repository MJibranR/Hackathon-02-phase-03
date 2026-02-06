# backend/src/models/message.py
from datetime import datetime
from typing import Optional

from sqlmodel import Field, Relationship, SQLModel

class Message(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(foreign_key="conversation.id", index=True)
    role: str = Field(nullable=False) # 'user' or 'assistant'
    content: str = Field(nullable=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship to Conversation model
    conversation: "Conversation" = Relationship(back_populates="messages")
