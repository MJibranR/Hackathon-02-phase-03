# backend/tests/test_conversation_service.py
from datetime import datetime

import pytest
from sqlmodel import Session, create_engine, SQLModel

from backend.src.models.user import User
from backend.src.models.conversation import Conversation
from backend.src.models.message import Message
from backend.src.services.conversation_service import ConversationService
from backend.src.services.message_service import MessageService

@pytest.fixture(name="test_session")
def test_session_fixture():
    engine = create_engine("sqlite:///./test.db")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)

@pytest.fixture(name="conversation_service")
def conversation_service_fixture(test_session: Session):
    return ConversationService(test_session)

@pytest.fixture(name="message_service")
def message_service_fixture(test_session: Session):
    return MessageService(test_session)

@pytest.fixture(name="test_user")
def test_user_fixture(test_session: Session):
    user = User(
        email="test@example.com",
        name="Test User",
        password_hash="hashed_password"
    )
    test_session.add(user)
    test_session.commit()
    test_session.refresh(user)
    return user

def test_create_conversation(conversation_service: ConversationService, test_user: User):
    conversation = conversation_service.create_conversation(test_user.id)
    assert conversation.id is not None
    assert conversation.user_id == test_user.id

def test_get_conversation(conversation_service: ConversationService, test_user: User):
    created_conversation = conversation_service.create_conversation(test_user.id)
    retrieved_conversation = conversation_service.get_conversation(created_conversation.id)
    assert retrieved_conversation == created_conversation

def test_get_user_conversations(conversation_service: ConversationService, test_user: User):
    conv1 = conversation_service.create_conversation(test_user.id)
    conv2 = conversation_service.create_conversation(test_user.id)
    conversations = conversation_service.get_user_conversations(test_user.id)
    assert len(conversations) == 2
    assert conv1 in conversations
    assert conv2 in conversations

def test_delete_conversation(conversation_service: ConversationService, test_user: User):
    conversation = conversation_service.create_conversation(test_user.id)
    result = conversation_service.delete_conversation(conversation.id)
    assert result is True
    assert conversation_service.get_conversation(conversation.id) is None

def test_create_message(message_service: MessageService, conversation_service: ConversationService, test_user: User):
    conversation = conversation_service.create_conversation(test_user.id)
    message = message_service.create_message(conversation.id, "user", "Hello")
    assert message.id is not None
    assert message.content == "Hello"

def test_get_message(message_service: MessageService, conversation_service: ConversationService, test_user: User):
    conversation = conversation_service.create_conversation(test_user.id)
    created_message = message_service.create_message(conversation.id, "user", "Test message")
    retrieved_message = message_service.get_message(created_message.id)
    assert retrieved_message == created_message

def test_get_conversation_messages(message_service: MessageService, conversation_service: ConversationService, test_user: User):
    conversation = conversation_service.create_conversation(test_user.id)
    msg1 = message_service.create_message(conversation.id, "user", "Msg 1")
    msg2 = message_service.create_message(conversation.id, "assistant", "Msg 2")
    messages = message_service.get_conversation_messages(conversation.id)
    assert len(messages) == 2
    assert msg1 in messages
    assert msg2 in messages

def test_update_message(message_service: MessageService, conversation_service: ConversationService, test_user: User):
    conversation = conversation_service.create_conversation(test_user.id)
    message = message_service.create_message(conversation.id, "user", "Original content")
    updated_message = message_service.update_message(message.id, "Updated content")
    assert updated_message.content == "Updated content"

def test_delete_message(message_service: MessageService, conversation_service: ConversationService, test_user: User):
    conversation = conversation_service.create_conversation(test_user.id)
    message = message_service.create_message(conversation.id, "user", "Message to delete")
    result = message_service.delete_message(message.id)
    assert result is True
    assert message_service.get_message(message.id) is None
