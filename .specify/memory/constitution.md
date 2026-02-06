<!--
<SyncImpactReport>
<VersionChange>1.0.0 -> 2.0.0</VersionChange>
<ModifiedPrinciples>
    - All principles were effectively replaced by the new comprehensive constitution.
</ModifiedPrinciples>
<AddedSections>
    - PROJECT OVERVIEW
    - CORE PRINCIPLES
    - TECHNOLOGY STACK
    - ARCHITECTURE RULES
    - API DESIGN
    - DATABASE SCHEMA
    - CODE QUALITY STANDARDS
    - SECURITY REQUIREMENTS
    - DEPLOYMENT REQUIREMENTS
    - DEVELOPMENT WORKFLOW
    - CONSTRAINTS
    - SUCCESS CRITERIA
</AddedSections>
<RemovedSections>
    - (None - this is a full replacement)
</RemovedSections>
<TemplatesRequiringUpdates>
    - .specify/templates/plan-template.md: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/templates/spec-template.md: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/templates/tasks-template.md: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.adr.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.analyze.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.checklist.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.clarify.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.constitution.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.git.commit_pr.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.implement.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.phr.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.plan.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.reverse-engineer.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.specify.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.tasks.toml: ✅ aligned (no specific updates needed for this constitution change)
    - .specify/commands/sp.taskstoissues.toml: ✅ aligned (no specific updates needed for this constitution change)
    - README.md: ⚠ pending (Review and update based on new constitution details)
    - CLAUDE.md: ⚠ pending (Review and update based on new constitution details)
</TemplatesRequiringUpdates>
<FollowUpTODOs>
    - PROJECT_LEAD: Identify and add the project lead to the governance section if desired.
    - CODE_REPOSITORY: Add the project's code repository URL to the governance section.
    - ISSUE_TRACKING_SYSTEM: Add the issue tracking system details to the governance section.
    - CHANGE_CONTROL_PROCESS: Detail a more explicit change control process in governance.
    - COMPLIANCE_REVIEW_INTERVAL: Define the interval for compliance reviews.
</FollowUpTODOs>
</SyncImpactReport>
# PHASE III CONSTITUTION - AI CHATBOT

## PROJECT OVERVIEW
To build on the multi-user todo web application by integrating an AI-powered chatbot interface for natural language task management. The chatbot will be the primary interaction method, with the traditional UI serving as a fallback.

## CORE PRINCIPLES

### I. AI-Native Interface
- Chatbot as the primary method for user interaction.
- Natural language commands for all task operations.
- Conversational and context-aware responses.
- Traditional UI remains available as a secondary interface.

### II. Stateless Architecture
- The backend server MUST NOT hold any conversational state in memory.
- All conversation history and application data MUST be persisted in the database.
- The system must be horizontally scalable and restart-safe.

### III. Spec-Driven Development
- No code should be written without a corresponding specification.
- AI agents will be used to generate code based on human-written specs.
- Iteration and refinement will occur through updates to the specifications.

### IV. Enhanced Security
- All API requests MUST be authenticated using JWT.
- All data access MUST be strictly filtered by `user_id` to ensure data isolation.
- MCP tools MUST verify ownership before performing any operation.
- API keys and other secrets MUST be stored in environment variables, not in code.

### V. Backward Compatibility
- All existing features from Phase II, including the REST API and traditional UI, MUST be maintained.
- The new chatbot functionality should complement, not break, existing functionality.

## TECHNOLOGY STACK

Frontend:
- OpenAI ChatKit component for the chat interface.
- Next.js 16+ (App Router)
- TypeScript (strict mode)
- Tailwind CSS

Backend:
- OpenAI Agents SDK (using GPT-4)
- Official MCP SDK (Python)
- 5 dedicated MCP tools for task operations.
- A new chat endpoint: `POST /api/{user_id}/chat`

Database (New Tables):
- `conversations` (id, user_id, created_at)
- `messages` (id, conversation_id, role, content, created_at)

External Services:
- OpenAI API for GPT-4 access.
- ChatKit domain allowlisting.

## ARCHITECTURE RULES

Chat Architecture Flow:
1. User sends a message via the ChatKit UI.
2. Frontend sends a `POST` request to `/api/{user_id}/chat`.
3. Backend fetches the user's conversation history from the database.
4. Backend initializes and runs the OpenAI Agent with the conversation history.
5. The Agent calls one or more of the 5 MCP tools as needed to fulfill the user's request.
6. The Agent generates a natural language response.
7. Backend saves the new user message and the assistant's response to the database.
8. The response is returned to the frontend to be displayed in the UI.
9. The server MUST NOT retain any state in memory after the request is complete.

MCP Tools (5 Total):
- `add_task(user_id, title, description)`
- `list_tasks(user_id, status)`
- `complete_task(user_id, task_id)`
- `delete_task(user_id, task_id)`
- `update_task(user_id, task_id, title, description)`

All tools MUST validate the `user_id`, filter all database operations by ownership, return structured results, and handle potential errors gracefully.

## API DESIGN

New Chat Endpoint:
- `POST /api/{user_id}/chat`
- **Request Body:** `{ "conversation_id": Optional[int], "message": str }`
- **Response Body:** `{ "conversation_id": int, "response": str, "tool_calls": List[Dict] }`

Natural Language Commands:
The AI Agent should be able to understand and execute commands like:
- "Add a task to buy milk" → `add_task`
- "Show me my tasks" → `list_tasks`
- "Mark task 3 as done" → `complete_task`
- "Delete the grocery task" → `delete_task`
- "Change task 1 to 'call mom'" → `update_task`

## DATABASE SCHEMA (New Tables)

`conversations`:
- `id` SERIAL PRIMARY KEY
- `user_id` VARCHAR REFERENCES `users(id)`
- `created_at` TIMESTAMP
- INDEX on `user_id`

`messages`:
- `id` SERIAL PRIMARY KEY
- `conversation_id` INT REFERENCES `conversations(id)`
- `role` VARCHAR ('user' or 'assistant')
- `content` TEXT
- `created_at` TIMESTAMP
- INDEX on `conversation_id`

## ENVIRONMENT VARIABLES (New)

Frontend:
- `NEXT_PUBLIC_OPENAI_DOMAIN_KEY`

Backend:
- `OPENAI_API_KEY`
- `GEMINI_API_KEY`

## STATELESS DESIGN (Critical)
Every request to the chat endpoint must be atomic and stateless from the server's perspective. The execution flow for every request is:
1. Fetch history from the database.
2. Process with the AI model.
3. Save new state back to the database.
4. Return the response.
5. Forget everything.

There will be no in-memory conversation cache or session storage. The database is the single source of truth.

## SUCCESS CRITERIA
- ✅ ChatKit UI is successfully integrated into the frontend.
- ✅ Natural language commands for all 5 MCP tools are working correctly.
- ✅ The OpenAI Agent responds accurately and conversationally.
- ✅ Conversation history is persisted across sessions.
- ✅ The server architecture is verified to be stateless.
- ✅ All Phase II features, including the traditional UI, remain fully functional.
- ✅ A demo video showcasing the chat interaction is produced.

## Governance
This constitution sets forth the core principles and guidelines for the development of the PHASE III CONSTITUTION - AI CHATBOT project.
Amendments to this constitution must be proposed, documented, and approved by the project lead.
All changes to the constitution will follow semantic versioning rules: MAJOR for backward-incompatible changes, MINOR for new sections or principles, and PATCH for clarifications or fixes.
Compliance with this constitution will be regularly reviewed and enforced throughout the development lifecycle.

**Version**: 2.0.0 | **Ratified**: 2026-01-25 | **Last Amended**: 2026-02-05