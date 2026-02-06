# backend/tests/test_models.py
from datetime import datetime

import pytest
from sqlmodel import Session, create_engine, SQLModel

from backend.src.models.user import User
from backend.src.models.conversation import Conversation
from backend.src.models.message import Message

# Use an in-memory SQLite database for testing
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine("sqlite:///./test.db")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine) # Clean up after tests

def test_create_conversation(session: Session):
    user = User(
        email="test@example.com",
        name="Test User",
        password_hash="hashed_password"
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    conversation = Conversation(user_id=user.id)
    session.add(conversation)
    session.commit()
    session.refresh(conversation)

    assert conversation.id is not None
    assert conversation.user_id == user.id
    assert isinstance(conversation.created_at, datetime)

def test_create_message(session: Session):
    user = User(
        email="test2@example.com",
        name="Test User 2",
        password_hash="hashed_password"
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    conversation = Conversation(user_id=user.id)
    session.add(conversation)
    session.commit()
    session.refresh(conversation)

    message = Message(conversation_id=conversation.id, role="user", content="Hello AI!")
    session.add(message)
    session.commit()
    session.refresh(message)

    assert message.id is not None
    assert message.conversation_id == conversation.id
    assert message.role == "user"
    assert message.content == "Hello AI!"
    assert isinstance(message.created_at, datetime)

def test_conversation_relationships(session: Session):
    user = User(
        email="test3@example.com",
        name="Test User 3",
        password_hash="hashed_password"
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    conversation = Conversation(user_id=user.id)
    session.add(conversation)
    session.commit()
    session.refresh(conversation)

    user_from_db = session.get(User, user.id)
    assert user_from_db.conversations[0].id == conversation.id

def test_message_relationships(session: Session):
    user = User(
        email="test4@example.com",
        name="Test User 4",
        password_hash="hashed_password"
    )
    session.add(user)
    session.commit()
    session.refresh(user)

    conversation = Conversation(user_id=user.id)
    session.add(conversation)
    session.commit()
    session.refresh(conversation)

    message = Message(conversation_id=conversation.id, role="user", content="Test message")
    session.add(message)
    session.commit()
    session.refresh(message)

    conversation_from_db = session.get(Conversation, conversation.id)
    assert conversation_from_db.messages[0].id == message.id
