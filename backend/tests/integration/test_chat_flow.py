# backend/tests/integration/test_chat_flow.py
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, create_engine, SQLModel

from backend.src.main import app
from backend.src.db import get_session, create_db_and_tables # Assuming main has the app
from backend.src.models.user import User
from backend.src.models.conversation import Conversation
from backend.src.models.message import Message
from backend.src.services.conversation_service import ConversationService
from backend.src.services.message_service import MessageService

# Mock the OpenAI API calls for testing purposes
# This is a placeholder and will need proper mocking once the agent is integrated
def mock_openai_chat_completion_create(*args, **kwargs):
    messages = kwargs.get('messages', [])
    last_message_content = messages[-1]['content'] if messages else ""

    if "add task" in last_message_content.lower():
        return {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": "Sure, I can add that. What is the task?",
                    "tool_calls": [{
                        "id": "call_123",
                        "function": {
                            "name": "add_task",
                            "arguments": "{\"user_id\": 1, \"title\": \"Buy groceries\"}"
                        }
                    }]
                }
            }]
        }
    return {
        "choices": [{
            "message": {
                "role": "assistant",
                "content": "I received your message: " + last_message_content
            }
        }]
    }

# Mock the OpenAI API calls for testing purposes
class MockOpenAIClient:
    def chat(self):
        return self
    def completions(self):
        return self
    def create(self, *args, **kwargs):
        return mock_openai_chat_completion_create(*args, **kwargs)

# Override the get_session dependency for tests
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine("sqlite:///./test.db")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)

@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        yield session

    app.dependency_overrides[get_session] = get_session_override
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()

@pytest.fixture(name="test_user")
def test_user_fixture(session: Session):
    user = User(
        email="integration@example.com",
        name="Integration Test User",
        password_hash="hashed_password"
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

def test_chat_flow_add_task(client: TestClient, test_user: User, session: Session):
    # This test will require proper authentication and agent implementation
    # For now, it's a placeholder to define the expected flow

    # Mock the internal calls the agent would make
    # e.g., task_service.add_task
    
    # Simulate an authenticated request (replace with actual JWT generation)
    # response = client.post(
    #     f"/api/{test_user.id}/chat",
    #     headers={"Authorization": "Bearer fake-jwt-token"},
    #     json={"message": "Add task to buy groceries"}
    # )
    
    # assert response.status_code == 200
    # response_data = response.json()
    # assert "conversation_id" in response_data
    # assert "response" in response_data
    # assert "tool_calls" in response_data
    # assert response_data["response"] == "Sure, I can add that. What is the task?" # Example expected AI response
    # assert len(response_data["tool_calls"]) == 1
    # assert response_data["tool_calls"][0]["tool"] == "add_task"
    
    # Verify database entry (requires task service mocking or actual task service)
    # tasks = session.exec(select(Task)).all() # Assuming a Task model
    # assert any(task.title == "Buy groceries" for task in tasks)
    pass
