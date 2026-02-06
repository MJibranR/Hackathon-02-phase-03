from typing import Optional, List, Dict
from fastapi import APIRouter, Depends, HTTPException, Path
from sqlmodel import Session
from pydantic import BaseModel
import google.generativeai as genai # Import Google's Generative AI client
import json # Added import for json
from datetime import datetime # Ensure datetime is imported

from ..db import get_session
from ..schemas import UserRead
from ..auth.jwt import get_current_user
from ..services.conversation_service import ConversationService
from ..services.message_service import MessageService
from ..models.message import Message as DBMessage
from ..agent.todo_agent import TodoAgent
from ..config import settings
from ..logger import logger


router = APIRouter()

# Response model matching openapi.yaml
class ToolCall(BaseModel):
    tool: str
    result: Dict

class ChatResponse(BaseModel):
    conversation_id: int
    response: str
    tool_calls: List[ToolCall]

# Pydantic model for reading messages (matching frontend MessageRead interface)
class MessageRead(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    created_at: datetime


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat_with_ai(
    user_id: str = Path(..., description="The ID of the user interacting with the chatbot."),
    conversation_id: Optional[int] = None,
    message: str = "",
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    logger.info(f"Chat request received for user {user_id}, conv_id {conversation_id}: {message}")

    # Ensure the authenticated user matches the user_id in the path
    if str(current_user.id) != user_id: # user_id from path is str, current_user.id is int
        logger.warning(f"Unauthorized chat access attempt: current_user.id={current_user.id} != user_id={user_id}")
        raise HTTPException(status_code=403, detail="Not authorized to access this user's chat.")

    conv_service = ConversationService(session)
    msg_service = MessageService(session)

    current_conv = None
    if conversation_id:
        current_conv = conv_service.get_conversation(conversation_id)
        # Check if conversation exists and belongs to the authenticated user
        if not current_conv or current_conv.user_id != current_user.id:
            logger.warning(f"Conversation {conversation_id} not found or not owned by user {current_user.id}")
            raise HTTPException(status_code=404, detail="Conversation not found or not owned by user.")
        logger.debug(f"Continuing conversation {conversation_id} for user {user_id}")
    else:
        # Create a new conversation if none provided
        current_conv = conv_service.create_conversation(current_user.id) # Use current_user.id (int)
        conversation_id = current_conv.id
        logger.info(f"Created new conversation {conversation_id} for user {user_id}")
    
    # Fetch message history for the current conversation
    message_history: List[DBMessage] = msg_service.get_conversation_messages(conversation_id)
    logger.debug(f"Fetched {len(message_history)} messages for conversation {conversation_id}")
    
    # Prepare messages for the AI agent (e.g., list of {"role": ..., "content": ...})
    ai_message_history = []
    # Add system message to guide the AI
    ai_message_history.append({"role": "system", "content": "You are a helpful AI assistant that manages user tasks. Use the provided tools to interact with the task management system. Always respond in a friendly and concise manner. If you complete a task, confirm it. If you need more information, ask for it."})

    for msg in message_history:
        # Gemini expects 'user' or 'model' roles. Convert 'assistant' to 'model'.
        role = 'user' if msg.role == 'user' else 'model'
        ai_message_history.append({"role": role, "content": msg.content})

    # Add the current user message to the history for agent processing
    ai_message_history.append({"role": "user", "content": message})

    # Initialize Gemini client and agent
    try:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model_name = "models/gemini-2.0-flash-lite"
        gemini_model = genai.GenerativeModel(model_name)
        logger.debug(f"Gemini client initialized with model: {model_name}")
    except AttributeError:
        logger.error("GEMINI_API_KEY not configured in settings.")
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY not configured in settings.")
    except Exception as e:
        logger.error(f"Failed to initialize Gemini client: {e}")
        raise HTTPException(status_code=500, detail="Failed to initialize AI service.")
    
    todo_agent = TodoAgent(gemini_model, session, current_user.id)
    logger.info(f"Calling TodoAgent for conversation {conversation_id}")
    try:
        agent_response = todo_agent.run(ai_message_history)
        logger.info(f"Agent responded for conversation {conversation_id}. Tool calls: {agent_response['tool_calls']}")
    except Exception as e:
        logger.error(f"Error running TodoAgent for conversation {conversation_id}: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="AI agent encountered an error.")
    
    # Save user message to DB
    try:
        msg_service.create_message(
            conversation_id=conversation_id,
            role="user",
            content=message
        )
        logger.debug(f"User message saved for conversation {conversation_id}.")
    except Exception as e:
        logger.error(f"Failed to save user message for conversation {conversation_id}: {e}", exc_info=True)
        # Continue execution as agent response might still be valid

    # Save AI response to DB
    ai_response_content = agent_response["response"]
    if agent_response["tool_calls"]:
        # Optionally, format tool calls into the message content for persistence
        tool_call_info = json.dumps([tc for tc in agent_response["tool_calls"]]) # Simplified
        ai_response_content += f"\n\n(Tool calls: {tool_call_info})"

    try:
        msg_service.create_message(
            conversation_id=conversation_id,
            role="assistant", # Save as 'assistant' in DB for consistency
            content=ai_response_content
        )
        logger.debug(f"Assistant message saved for conversation {conversation_id}.")
    except Exception as e:
        logger.error(f"Failed to save assistant message for conversation {conversation_id}: {e}", exc_info=True)
        # This is critical, but we might have already sent response if it happened after return

    return ChatResponse(
        conversation_id=conversation_id,
        response=agent_response["response"],
        tool_calls=[ToolCall(**tc) for tc in agent_response["tool_calls"]]
    )

@router.get("/{user_id}/conversations/{conversation_id}/messages", response_model=List[MessageRead])
async def get_conversation_messages_api(
    user_id: str = Path(..., description="The ID of the user."),
    conversation_id: int = Path(..., description="The ID of the conversation."),
    current_user: UserRead = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    logger.info(f"Fetch messages request received for user {user_id}, conversation {conversation_id}")
    # Ensure the authenticated user matches the user_id in the path
    if str(current_user.id) != user_id:
        logger.warning(f"Unauthorized messages access attempt: current_user.id={current_user.id} != user_id={user_id}")
        raise HTTPException(status_code=403, detail="Not authorized to access this user's data.")

    conv_service = ConversationService(session)
    # Verify conversation ownership
    conversation = conv_service.get_conversation(conversation_id)
    if not conversation or conversation.user_id != current_user.id:
        logger.warning(f"Conversation {conversation_id} not found or not owned by user {current_user.id} during fetch.")
        raise HTTPException(status_code=404, detail="Conversation not found or not owned by user.")

    msg_service = MessageService(session)
    messages = msg_service.get_conversation_messages(conversation_id)
    logger.debug(f"Returned {len(messages)} messages for conversation {conversation_id}.")
    return messages