# backend/src/services/conversation_service.py
from typing import Optional, List

from sqlmodel import Session, select

from ..models.conversation import Conversation
from ..models.message import Message

class ConversationService:
    def __init__(self, session: Session):
        self.session = session

    def create_conversation(self, user_id: int) -> Conversation:
        conversation = Conversation(user_id=user_id)
        self.session.add(conversation)
        self.session.commit()
        self.session.refresh(conversation)
        return conversation

    def get_conversation(self, conversation_id: int) -> Optional[Conversation]:
        statement = select(Conversation).where(Conversation.id == conversation_id)
        conversation = self.session.exec(statement).first()
        return conversation

    def get_user_conversations(self, user_id: int) -> List[Conversation]:
        statement = select(Conversation).where(Conversation.user_id == user_id).order_by(Conversation.created_at)
        conversations = self.session.exec(statement).all()
        return conversations

    def delete_conversation(self, conversation_id: int) -> bool:
        conversation = self.session.get(Conversation, conversation_id)
        if conversation:
            self.session.delete(conversation)
            self.session.commit()
            return True
        return False
