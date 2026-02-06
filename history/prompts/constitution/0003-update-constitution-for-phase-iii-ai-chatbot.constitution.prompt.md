---
id: 0003
title: Update Constitution for Phase III AI Chatbot
stage: constitution
date: 2026-02-05
surface: agent
model: Gemini
feature: none
branch: main
user: MJibranR
command: /sp.constitution
labels: ["constitution", "phase-iii", "ai-chatbot"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - .specify/memory/constitution.md
tests:
 - none
---

## Prompt

/sp.constitution PHASE III CONSTITUTION - AI CHATBOT

PROJECT PHASE
Phase III: AI-Powered Chatbot Interface
Builds on: Phase II (Web app with auth)
Goal: Natural language task management via chat

CORE ADDITIONS

AI-Native Interface:
- ChatBot primary interaction method
- Natural language commands
- Conversational responses
- Traditional UI remains as fallback

Stateless Architecture:
- Server holds NO state in memory
- All conversation history in database
- Horizontally scalable
- Restart-safe

TECHNOLOGY ADDITIONS

Frontend:
- OpenAI ChatKit component
- Chat UI display
- Message history view

Backend:
- OpenAI Agents SDK (GPT-4)
- Official MCP SDK (Python)
- 5 MCP tools for task operations
- Chat endpoint: POST /api/{user_id}/chat

Database (New Tables):
- conversations (id, user_id, created_at)
- messages (id, conversation_id, role, content, created_at)

External Services:
- OpenAI API (GPT-4 access)
- ChatKit domain allowlist

ARCHITECTURE FLOW

1. User types message in ChatKit
2. POST to /api/{user_id}/chat
3. Backend fetches conversation history from DB
4. Backend runs OpenAI Agent with history
5. Agent calls MCP tools as needed
6. Agent generates response
7. Backend saves message and response to DB
8. Return response to frontend
9. Server forgets everything (stateless)

MCP TOOLS (5 Total)

1. add_task(user_id, title, description)
2. list_tasks(user_id, status)
3. complete_task(user_id, task_id)
4. delete_task(user_id, task_id)
5. update_task(user_id, task_id, title, description)

All tools:
- Validate user_id
- Filter by ownership
- Return structured results
- Handle errors

CHAT ENDPOINT

POST /api/{user_id}/chat
Request: {conversation_id?, message}
Response: {conversation_id, response, tool_calls[]}

NATURAL LANGUAGE COMMANDS

User says → Agent does:
- "Add task to buy milk" → add_task
- "Show my tasks" → list_tasks
- "Mark task 3 done" → complete_task
- "Delete grocery task" → delete_task
- "Change task 1 to call mom" → update_task

SECURITY (Enhanced)

- Conversations filtered by user_id
- MCP tools verify ownership
- OpenAI API key in env variable
- ChatKit domain allowlist configured
- JWT required for all requests

DATABASE SCHEMA (New)

conversations:
- id SERIAL PRIMARY KEY
- user_id VARCHAR REFERENCES users(id)
- created_at TIMESTAMP
INDEX on user_id

messages:
- id SERIAL PRIMARY KEY
- conversation_id INT REFERENCES conversations(id)
- role VARCHAR ('user' or 'assistant')
- content TEXT
- created_at TIMESTAMP
INDEX on conversation_id

ENVIRONMENT VARIABLES (New)

Frontend:
- NEXT_PUBLIC_OPENAI_DOMAIN_KEY

Backend:
- OPENAI_API_KEY

STATELESS DESIGN (Critical)

Every Request:
1. Fetch history from database
2. Process with AI
3. Save to database
4. Return response
5. Forget everything

No Memory Between Requests:
- No conversation cache
- No session storage
- No in-memory state
- Database is single source of truth

SUCCESS CRITERIA

✅ ChatKit UI integrated
✅ Natural language commands work
✅ OpenAI Agent responds correctly
✅ 5 MCP tools functional
✅ Conversation history persists
✅ Stateless server verified
✅ Traditional UI still works
✅ Demo video with chat interaction

BACKWARD COMPATIBILITY

Phase II Features (Maintained):
- REST API endpoints
- Traditional task UI
- User authentication
- All existing functionality

CONSTRAINTS

Development:
- No manual coding
- Spec-Kit Plus workflow
- AI-generated only

Technical:
- OpenAI API access required
- ChatKit domain allowlist needed
- Stateless server mandatory
- Database for all state (USE GEMINI_API_KEY)

## Response snapshot

Updated the project constitution to version 2.0.0 for Phase III, focusing on the AI Chatbot interface. The new constitution outlines principles like AI-Native Interface and Stateless Architecture.

## Outcome

- ✅ Impact: Project constitution updated to reflect new phase and principles.
- 🧪 Tests: none
- 📁 Files: .specify/memory/constitution.md
- 🔁 Next prompts: Suggested commit message: 'docs: amend constitution to v2.0.0 for Phase III AI Chatbot'
- 🧠 Reflection: The new constitution provides a solid foundation for the AI-chatbot phase.

## Evaluation notes (flywheel)

- Failure modes observed: create-phr.sh script failed due to missing WSL.
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): Ensure WSL is installed or use agent-native PHR creation.
