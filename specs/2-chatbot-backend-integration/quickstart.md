# Quickstart: Chatbot Feature

**Date**: 2026-02-05

This document provides a quick guide to getting started with and testing the new chatbot feature.

## Prerequisites

-   A running instance of the backend API with the new chat endpoint enabled.
-   A running instance of the frontend application.
-   An OpenAI API key configured in the backend environment variables.
-   The necessary domain allowlisting configured for OpenAI ChatKit.

## Using the Chatbot

1.  **Access the Chat Interface**: Navigate to the `/chat` route in your frontend application.
2.  **Login**: Ensure you are logged in to the application to authenticate your chat session.
3.  **Start Chatting**: Type your natural language commands into the input field at the bottom of the chat interface.

    *   **Add a Task**: Try "Add task to buy milk".
    *   **List Tasks**: Try "Show all my tasks" or "What's pending?".
    *   **Complete a Task**: If you have a task with ID 1, try "Mark task 1 complete".
    *   **Delete a Task**: Try "Delete the task to call mom".
    *   **Update a Task**: Try "Change task 1 to 'call dad'".

4.  **Observe Responses**: The AI assistant will respond conversationally, confirming actions or providing requested information.
5.  **Conversation Persistence**: Refresh the page to see that your conversation history is reloaded.

## Key API Endpoint

The primary backend endpoint for the chatbot is:

`POST /api/{user_id}/chat`

**Request Body Example**:

```json
{
  "conversation_id": null,
  "message": "Add task to buy milk"
}
```

**Response Body Example**:

```json
{
  "conversation_id": 456,
  "response": "I've added 'Buy milk' to your tasks.",
  "tool_calls": [
    {
      "tool": "add_task",
      "result": {"task_id": 7, "status": "created"}
    }
  ]
}
```

## Troubleshooting

-   **"Connection lost"**: Check if your backend API is running and accessible from the frontend.
-   **"Unauthorized"**: Ensure you are logged in and your JWT token is valid.
-   **AI not responding as expected**: Verify your OpenAI API key is correctly configured and the OpenAI Agent in the backend is properly initialized with MCP tools.
