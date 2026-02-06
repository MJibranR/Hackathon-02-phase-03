---
id: 0001
title: Specify Chatbot with Backend Integration
stage: spec
date: 2026-02-05
surface: agent
model: Gemini
feature: 2-chatbot-backend-integration
branch: 2-chatbot-backend-integration
user: MJibranR
command: /sp.specify
labels: ["spec", "chatbot", "backend-integration"]
links:
  spec: specs/2-chatbot-backend-integration/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/2-chatbot-backend-integration/spec.md
 - specs/2-chatbot-backend-integration/checklists/requirements.md
tests:
 - none
---

## Prompt

SPEC 1: CHATBOT INTERFACE WITH BACKEND INTEGRATION FEATURE Natural language todo management via ChatKit UI integrated with AI backend USER STORY As a user, I can manage tasks by chatting with AI assistant that calls backend MCP tools and provides real-time responses with good UI/UX. REQUIREMENTS FR-1: ChatKit Frontend Integration - Install OpenAI ChatKit component in Next.js - Add domain to OpenAI allowlist - Configure domain key in environment - Create /chat page with ChatKit UI - Modern, clean chat interface design - Responsive layout (mobile, tablet, desktop) FR-2: Backend Agent Integration - Connect ChatKit to FastAPI backend - POST /api/{user_id}/chat endpoint - Backend receives messages and conversation_id - OpenAI Agent processes requests - Agent calls MCP tools as needed - Backend returns AI responses - Real-time message updates FR-3: Natural Language Support User can say → Backend Agent does: - "Add task to buy groceries" → Calls add_task tool - "Show all tasks" → Calls list_tasks tool - "What's pending?" → Calls list_tasks with status filter - "Mark task 3 complete" → Calls complete_task tool - "Delete meeting task" → Calls delete_task tool - "Update task 1 to call mom" → Calls update_task tool - "What did I complete?" → Calls list_tasks for completed FR-4: UI/UX Design Chat Interface: - User messages: right side, blue background - AI messages: left side, gray background - Avatar icons for user and AI - Timestamps on all messages - Smooth scroll behavior - Loading indicator while AI thinks - Error messages in red toast notifications Message Input: - Text input at bottom (sticky) - Send button or Enter key - Disabled while processing - Character counter (optional) - Auto-focus on load Navigation: - Header with app title - New conversation button - Conversation list sidebar (optional) - Back to traditional UI link - Logout button FR-5: Conversation Management - Messages persist to database via backend - Conversation history loads on page refresh - Can resume previous conversations - Can start new conversations - Conversation ID passed in requests - Backend fetches history from DB FR-6: Real-Time Feedback - Show "AI is typing..." indicator - Display loading spinner during API call - Optimistic UI updates for user messages - Confirm when tools execute successfully - Show which tools were called (optional debug mode) FR-7: Error Handling - Network errors: "Connection lost. Retry?" - API errors: Display backend error message - Token expired: Redirect to login - Invalid commands: AI asks for clarification - Graceful degradation ACCEPTANCE CRITERIA Frontend: ✅ ChatKit installed and rendering ✅ Domain added to OpenAI allowlist ✅ /chat page accessible and responsive ✅ Good UI with proper spacing and colors ✅ Messages display with avatars and timestamps ✅ Input box sticky at bottom ✅ Loading states visible Backend Integration: ✅ POST /api/{user_id}/chat endpoint working ✅ JWT token sent in Authorization header ✅ Backend receives message and conversation_id ✅ OpenAI Agent processes in backend ✅ MCP tools called correctly ✅ Response returned to frontend ✅ Frontend displays AI response Natural Language: ✅ All 7 example commands work ✅ AI understands command variations ✅ AI responds in friendly, conversational tone ✅ Tool execution confirmed in response ✅ Results displayed clearly Persistence: ✅ Conversation history persists ✅ Page refresh loads history ✅ Can resume old conversations ✅ Can start new conversations ✅ All messages saved to database via backend TECHNICAL IMPLEMENTATION Frontend (Next.js): File: frontend/app/chat/page.tsx - ChatKit component integration - API client call to backend - Conversation state management - Message display logic File: frontend/lib/api.ts - chatSendMessage(userId, conversationId, message) function - Returns: {conversation_id, response, tool_calls} - Includes JWT token in headers File: frontend/components/chat/ - MessageBubble.tsx (user/AI message display) - ChatInput.tsx (input box + send button) - ConversationHeader.tsx (title, new chat button) - LoadingIndicator.tsx (AI typing indicator) Backend (FastAPI): File: backend/routes/chat.py - POST /api/{user_id}/chat endpoint - Accepts: {conversation_id?, message} - Fetches conversation history from DB - Calls OpenAI Agent with history + new message - Saves user message and AI response to DB - Returns: {conversation_id, response, tool_calls} File: backend/agent/todo_agent.py - OpenAI Agent initialization - MCP tools registered - System prompt configured - Agent execution logic API REQUEST/RESPONSE Request: POST /api/user123/chat Headers: {Authorization: "Bearer <jwt>"} Body: { "conversation_id": 456, "message": "Add task to buy milk" } Response: { "conversation_id": 456, "response": "I've added 'Buy milk' to your tasks.", "tool_calls": [ { "tool": "add_task", "result": {"task_id": 7, "status": "created"} } ] } UI DESIGN SPECS Color Scheme: - User messages: bg-blue-500, text-white - AI messages: bg-gray-200, text-gray-900 - Input box: bg-white, border-gray-300 - Send button: bg-blue-600, hover:bg-blue-700 - Loading: text-gray-500 Layout: - Header: h-16, fixed top, bg-white, shadow - Messages: flex-1, overflow-y-auto, p-4 - Input: fixed bottom, p-4, bg-white, border-top Typography: - Messages: text-sm, font-normal - Timestamps: text-xs, text-gray-500 - AI name: text-xs, font-semibold Spacing: - Message gap: space-y-4 - Message padding: p-3, rounded-lg - Input padding: p-2 Responsive: - Mobile: Full width, no sidebar - Tablet: 2/3 width, optional sidebar - Desktop: Max 800px width, centered TECHNICAL NOTES Frontend → Backend Flow: 1. User types message in ChatKit 2. Frontend calls api.chatSendMessage() 3. Backend receives at POST /api/{user_id}/chat 4. Backend fetches conversation from DB 5. Backend runs OpenAI Agent 6. Agent calls MCP tools 7. Backend saves messages to DB 8. Backend returns response 9. Frontend displays AI message 10. Conversation updated in UI Environment Variables: Frontend: - NEXT_PUBLIC_API_URL=https://backend.com - NEXT_PUBLIC_OPENAI_DOMAIN_KEY=xxx Backend: - OPENAI_API_KEY=sk-xxx - DATABASE_URL=postgresql://... - BETTER_AUTH_SECRET=xxx OUT OF SCOPE ❌ Voice input/output ❌ File attachments ❌ Message editing/deletion ❌ Typing indicators (advanced) ❌ Read receipts ❌ Multi-language ❌ Custom AI personality ❌ Conversation folders ❌ Message search ❌ Export conversations

## Response snapshot

Created a new feature specification for the Chatbot Interface with Backend Integration. This includes the spec file, a new branch `2-chatbot-backend-integration`, and a requirements checklist. The specification is complete and ready for the planning phase.

## Outcome

- ✅ Impact: New feature specification created.
- 🧪 Tests: none
- 📁 Files: specs/2-chatbot-backend-integration/spec.md, specs/2-chatbot-backend-integration/checklists/requirements.md
- 🔁 Next prompts: /sp.plan
- 🧠 Reflection: The provided user input was a well-structured spec, which made the process straightforward.

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): N/A
