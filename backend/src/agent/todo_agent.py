# backend/src/agent/todo_agent.py
import json
from typing import List, Dict, Any, Optional

import google.generativeai as genai
from google.generativeai.types import Tool as GeminiTool # Import Tool type explicitly
from sqlmodel import Session

from ..services.task_service import TaskService
from ..services.conversation_service import ConversationService
from ..models.task import Task


class TodoAgent:
    def __init__(self, generative_model: genai.GenerativeModel, session: Session, user_id: int):
        self.model = generative_model
        self.session = session
        self.user_id = user_id
        self.task_service = TaskService(session)
        self.conversation_service = ConversationService(session)

        # Define the tools the agent can use in Gemini format
        # Note: Gemini's tool definition is slightly different from OpenAI's
        self.tools: List[GeminiTool] = [
            GeminiTool(function_declarations=[
                {
                    "name": "add_task",
                    "description": "Adds a new task for the specified user.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": { "type": "integer", "description": "The ID of the user for whom to add the task." },
                            "title": { "type": "string", "description": "The title or content of the task." },
                            "description": { "type": "string", "description": "An optional detailed description for the task." }
                        },
                        "required": ["user_id", "title"]
                    }
                }
            ]),
            GeminiTool(function_declarations=[
                {
                    "name": "list_tasks",
                    "description": "Lists tasks for the specified user, optionally filtered by status.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": { "type": "integer", "description": "The ID of the user whose tasks to list." },
                            "status": { "type": "string", "enum": ["pending", "completed", "all"], "description": "Filter tasks by status (pending, completed, or all). Defaults to pending." }
                        },
                        "required": ["user_id"]
                    }
                }
            ]),
            GeminiTool(function_declarations=[
                {
                    "name": "complete_task",
                    "description": "Marks a specified task as complete for a user.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": { "type": "integer", "description": "The ID of the user who owns the task." },
                            "task_id": { "type": "integer", "description": "The ID of the task to mark as complete." }
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            ]),
            GeminiTool(function_declarations=[
                {
                    "name": "delete_task",
                    "description": "Deletes a specified task for a user.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": { "type": "integer", "description": "The ID of the user who owns the task." },
                            "task_id": { "type": "integer", "description": "The ID of the task to delete." }
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            ]),
            GeminiTool(function_declarations=[
                {
                    "name": "update_task",
                    "description": "Updates the title or description of a specified task for a user.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "user_id": { "type": "integer", "description": "The ID of the user who owns the task." },
                            "task_id": { "type": "integer", "description": "The ID of the task to update." },
                            "title": { "type": "string", "description": "The new title for the task (optional)." },
                            "description": { "type": "string", "description": "The new description for the task (optional)." }
                        },
                        "required": ["user_id", "task_id"]
                    }
                }
            ])
        ]

    def run(self, message_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        # Gemini's generate_content expects a different message format
        # Convert message_history (roles 'user', 'assistant') to Gemini's format ('user', 'model')
        # and handle system messages within the first user message or implicitly if model supports
        
        # Prepare a chat session for Gemini. System messages need special handling.
        # For simplicity, if the first message is 'system', convert it to a user message
        # that sets the context. Otherwise, assume a standard turn-taking.
        
        gemini_formatted_history = []
        system_message_content = ""
        
        for msg in message_history:
            role = msg["role"]
            content = msg["content"]
            
            if role == "system":
                system_message_content = content
            elif role == "user":
                # If there's a system message, prepend it to the first user message
                if system_message_content:
                    gemini_formatted_history.append({"role": "user", "parts": [system_message_content + "\n" + content]})
                    system_message_content = "" # Clear system message after use
                else:
                    gemini_formatted_history.append({"role": "user", "parts": [content]})
            elif role == "assistant": # Convert 'assistant' to 'model' for Gemini
                gemini_formatted_history.append({"role": "model", "parts": [content]})
            # Assuming 'tool' role messages are not directly in the input message_history from chat.py
            # If they were, they'd need to be handled as FunctionResponse parts, which is more complex.

        # If there's a system message that wasn't prepended to a user message (e.g., first message is system)
        if system_message_content:
            # This case should ideally be covered by prepending. If not, it means history was just system.
            # In a chat model, system instructions are typically within the user's turn or start_chat context.
            # Forcing it as a user message if no other user message came immediately after it.
            if not gemini_formatted_history or gemini_formatted_history[0]["role"] != "user":
                gemini_formatted_history.insert(0, {"role": "user", "parts": [system_message_content]})
            else:
                gemini_formatted_history[0]["parts"][0] = system_message_content + "\n" + gemini_formatted_history[0]["parts"][0]

        try:
            response = self.model.generate_content(
                gemini_formatted_history, # Pass the entire prepared history
                tools=self.tools,
                tool_config={"function_calling_config": {"mode": "AUTO"}} # Ensure tool calling is enabled
            )
        except Exception as e:
            # Handle potential model errors, e.g., safety violations
            return {"response": f"AI model encountered an error: {str(e)}", "tool_calls": []}
        
        
        # Check if the model wanted to call a tool
        try:
            function_call = response.candidates[0].content.parts[0].function_call
        except (AttributeError, IndexError):
            function_call = None
        
        tool_calls_info = []
        if function_call:
            # Step 3: Call the tool
            available_functions = {
                "add_task": self._add_task,
                "list_tasks": self._list_tasks,
                "complete_task": self._complete_task,
                "delete_task": self._delete_task,
                "update_task": self._update_task,
            }
            
            function_name = function_call.name
            function_to_call = available_functions[function_name]
            function_args = {k: v for k, v in function_call.args.items()} # Convert protobuf to dict
            
            # Validate user_id against the agent's user_id for security
            if int(function_args.get("user_id")) != self.user_id: # Cast to int for comparison
                tool_output_result = {"status": "error", "message": f"Unauthorized access attempt to user_id {function_args.get('user_id')}. Operation blocked."}
            else:
                # Execute the tool and capture its output
                try:
                    # Remove user_id from args as it's already validated
                    del function_args["user_id"] 
                    tool_output_result = function_to_call(**function_args)
                except Exception as e:
                    tool_output_result = {"status": "error", "message": f"Error executing tool {function_name}: {str(e)}"}
            
            tool_calls_info.append({
                "tool": function_name,
                "result": tool_output_result
            })

            # Step 4: Send the info back to the model for a final response
            # Gemini typically does this by continuing the conversation with FunctionResponse
            
            # This is simplified. For full multi-turn tool use, one would use
            # `chat.send_message` with `FunctionResponse` parts.
            # For this agent, we will send the tool output back directly as content to get a final response.
            
            # Reconstruct history with function response for model to generate final text
            gemini_formatted_history.append({"role": "model", "parts": [genai.types.FunctionCall(function_call.name, function_call.args)]})
            gemini_formatted_history.append({"role": "user", "parts": [genai.types.FunctionResponse(function_call.name, tool_output_result)]})
            
            second_response = self.model.generate_content(gemini_formatted_history)
            
            return {
                "response": second_response.candidates[0].content.parts[0].text,
                "tool_calls": tool_calls_info
            }
        else:
            # If no tool call, just return the model's text response
            try:
                # Direct response is text
                return {"response": response.candidates[0].content.parts[0].text, "tool_calls": []}
            except (AttributeError, IndexError):
                # Handle cases where model might not return text (e.g. safety block)
                if response.candidates and response.candidates[0].finish_reason == 5: # FINISH_REASON_SAFETY
                    return {"response": "I'm sorry, I cannot respond to that due to safety concerns.", "tool_calls": []}
                return {"response": "I'm sorry, I didn't understand that.", "tool_calls": []}


    # --- Internal MCP Tool Implementations ---
    # These methods directly interact with the TaskService

    def _add_task(self, title: str, description: Optional[str] = None) -> Dict[str, Any]:
        try:
            task = self.task_service.create_task(self.user_id, title, description)
            return {"status": "success", "task_id": task.id, "title": task.title}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _list_tasks(self, status: str = "pending") -> Dict[str, Any]:
        try:
            tasks = self.task_service.get_tasks_by_user(self.user_id, status)
            task_list = [{"id": task.id, "title": task.title, "completed": task.completed} for task in tasks]
            return {"status": "success", "tasks": task_list}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _complete_task(self, task_id: int) -> Dict[str, Any]:
        try:
            task = self.task_service.update_task_status(self.user_id, task_id, completed=True)
            if task:
                return {"status": "success", "task_id": task.id, "title": task.title, "completed": task.completed}
            return {"status": "error", "message": f"Task {task_id} not found or not owned by user."}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _delete_task(self, task_id: int) -> Dict[str, Any]:
        try:
            result = self.task_service.delete_task(self.user_id, task_id)
            if result:
                return {"status": "success", "task_id": task_id}
            return {"status": "error", "message": f"Task {task_id} not found or not owned by user."}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _update_task(self, task_id: int, title: Optional[str] = None, description: Optional[str] = None) -> Dict[str, Any]:
        try:
            task = self.task_service.update_task(self.user_id, task_id, title=title, description=description)
            if task:
                return {"status": "success", "task_id": task.id, "title": task.title, "description": task.description}
            return {"status": "error", "message": f"Task {task_id} not found or not owned by user."}
        except Exception as e:
            return {"status": "error", "message": str(e)}