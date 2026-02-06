# backend/src/services/message_service.py
from typing import Optional, List

from sqlmodel import Session, select

from ..models.message import Message
from ..models.conversation import Conversation

class MessageService:
    def __init__(self, session: Session):
        self.session = session

    def create_message(self, conversation_id: int, role: str, content: str) -> Message:
        message = Message(conversation_id=conversation_id, role=role, content=content)
        self.session.add(message)
        self.session.commit()
        self.session.refresh(message)
        return message

    def get_message(self, message_id: int) -> Optional[Message]:
        statement = select(Message).where(Message.id == message_id)
        message = self.session.exec(statement).first()
        return message

    def get_conversation_messages(self, conversation_id: int) -> List[Message]:
        statement = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at)
        messages = self.session.exec(statement).all()
        return messages

    def update_message(self, message_id: int, content: str) -> Optional[Message]:
        message = self.session.get(Message, message_id)
        if message:
            message.content = content
            self.session.add(message)
            self.session.commit()
            self.session.refresh(message)
            return message
        return None

    def delete_message(self, message_id: int) -> bool:
        message = self.session.get(Message, message_id)
        if message:
            self.session.delete(message)
            self.session.commit()
            return True
        return False
