# Tasks: Chatbot Interface with Backend Integration

**Input**: Design documents from `/specs/2-chatbot-backend-integration/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: This feature explicitly requests tests as part of the implementation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `frontend/src/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Verify project environment and dependencies for the new feature.

- [X] T001 Verify OpenAI ChatKit and OpenAI Agents SDK are installable in frontend/ and backend/ respectively
- [X] T002 Verify necessary environment variables (NEXT_PUBLIC_OPENAI_DOMAIN_KEY, OPENAI_API_KEY) are configured for development environments

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented.

**⚠️ CRITICAL**: No user story work can begin until this phase is complete.

- [X] T003 Setup new database tables for `conversations` and `messages` in `backend/src/db/migrations/` (or similar migration system)
- [X] T004 Implement `Conversation` model in `backend/src/models/conversation.py`
- [X] T005 Implement `Message` model in `backend/src/models/message.py`
- [X] T006 Implement basic CRUD operations for `Conversation` and `Message` models in `backend/src/services/conversation_service.py` and `backend/src/services/message_service.py`
- [X] T007 [P] Configure backend environment variables: `OPENAI_API_KEY`, `GEMINI_API_KEY` (if used for tool calling)
- [X] T008 [P] Configure frontend environment variables: `NEXT_PUBLIC_OPENAI_DOMAIN_KEY`, `NEXT_PUBLIC_API_URL`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Natural Language Task Management (P1) 🎯 MVP

**Goal**: As a user, I can manage tasks by chatting with an AI assistant that calls backend MCP tools and provides real-time responses with good UI/UX.

**Independent Test**: Interact with the `/chat` page in the frontend, sending various natural language commands to add, list, complete, delete, and update tasks, and verify the AI's responses and task management outcomes.

### Tests for User Story 1

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T009 [P] [US1] Unit test `Conversation` and `Message` models in `backend/tests/test_models.py`
- [X] T010 [P] [US1] Unit test `conversation_service.py` and `message_service.py` for CRUD operations in `backend/tests/test_conversation_service.py`
- [X] T011 [P] [US1] Contract test for `POST /api/{user_id}/chat` endpoint (initial request/response structure) in `backend/tests/test_chat_api.py`
- [X] T012 [P] [US1] Unit test frontend API client `chatSendMessage` in `frontend/tests/lib/api.test.ts`
- [X] T013 [P] [US1] Unit test Chat UI components (e.g., `MessageBubble.tsx`, `ChatInput.tsx`) in `frontend/tests/components/chat/`
- [X] T014 [US1] Integration test: Sending "Add task..." command to AI and verifying database entry and AI response in `backend/tests/integration/test_chat_flow.py`
- [X] T015 [US1] E2E test: Full user journey for adding a task via chat on `/chat` page in `frontend/tests/e2e/chat.test.tsx`

### Implementation for User Story 1

- [X] T016 [P] [US1] Integrate OpenAI ChatKit component into `frontend/src/app/(main)/chat/page.tsx`
- [X] T017 [P] [US1] Develop core Chat UI components: `MessageBubble.tsx`, `ChatInput.tsx` in `frontend/src/components/chat/`
- [X] T018 [P] [US1] Implement frontend API client `chatSendMessage(userId, conversationId, message)` in `frontend/src/lib/api.ts` to call `POST /api/{user_id}/chat`
- [X] T019 [US1] Implement `POST /api/{user_id}/chat` endpoint in `backend/src/api/chat.py` to receive messages
- [X] T020 [US1] Implement logic in `backend/src/api/chat.py` to fetch conversation history from DB
- [X] T021 [US1] Initialize OpenAI Agent with 5 MCP tools (`add_task`, `list_tasks`, `complete_task`, `delete_task`, `update_task`) in `backend/src/agent/todo_agent.py`
- [X] T022 [US1] Implement logic in `backend/src/api/chat.py` to run OpenAI Agent with history and new message
- [X] T023 [US1] Implement logic in `backend/src/api/chat.py` to save user message and AI response to DB
- [X] T024 [US1] Implement frontend logic in `frontend/src/app/(main)/chat/page.tsx` to display AI response and update conversation UI
- [X] T025 [US1] Implement conversation history loading and display in `frontend/src/app/(main)/chat/page.tsx` on page refresh
- [X] T026 [US1] Implement real-time feedback (loading indicator, success confirmations) in `frontend/src/components/chat/` components
- [X] T027 [US1] Implement frontend error handling for network, API, and token expiration in `frontend/src/app/(main)/chat/page.tsx` and `frontend/src/lib/api.ts`
- [X] T028 [US1] Implement backend error handling for invalid commands and MCP tool failures in `backend/src/api/chat.py` and `backend/src/agent/todo_agent.py`
- [X] T029 [US1] Implement all 7 natural language commands via OpenAI Agent and MCP tools in `backend/src/agent/todo_agent.py`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories (in this case, the single user story) and overall quality.

- [X] T030 Refine Chat UI/UX according to detailed design specs in `spec.md` (Color Scheme, Layout, Typography, Spacing, Responsive) in `frontend/src/components/chat/`
- [X] T031 Update `quickstart.md` with instructions for using the new chatbot feature
- [X] T032 Update `README.md` to mention the new AI chatbot interface
- [X] T033 Conduct a thorough security review of the new chat endpoint and agent interactions
- [X] T034 Implement logging and monitoring for chat interactions and agent performance in `backend/src/logger.py` and `backend/src/api/chat.py`
- [X] T035 Review and optimize database queries for conversation history to ensure performance

---

## Dependencies & Execution Order

### Phase Dependencies

-   **Setup (Phase 1)**: No dependencies - can start immediately
-   **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
-   **User Stories (Phase 3+)**: All depend on Foundational phase completion
    -   User Story 1 can proceed directly after Foundational.
-   **Polish (Final Phase)**: Depends on all desired user stories being complete.

### User Story Dependencies

-   **User Story 1 (P1)**: Can start after Foundational (Phase 2). No dependencies on other stories (as there's only one).

### Within Each User Story

-   Tests MUST be written and FAIL before implementation.
-   Models before services.
-   Services before endpoints.
-   Core implementation before integration.
-   Story complete before moving to next priority.

### Parallel Opportunities

-   All Setup tasks marked [P] can run in parallel.
-   All Foundational tasks marked [P] can run in parallel (within Phase 2).
-   Within User Story 1, tasks marked [P] can run in parallel. For example, frontend UI components and API client can be developed concurrently with backend models and services once foundational tasks are complete.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1.  Complete Phase 1: Setup
2.  Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3.  Complete Phase 3: User Story 1
4.  **STOP and VALIDATE**: Test User Story 1 independently.
5.  Deploy/demo if ready.

### Incremental Delivery

1.  Complete Setup + Foundational → Foundation ready
2.  Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3.  Each story adds value without breaking previous stories (in this case, the single story).

---

## Notes

-   [P] tasks = different files, no dependencies.
-   [Story] label maps task to specific user story for traceability.
-   Each user story should be independently completable and testable.
-   Verify tests fail before implementing.
-   Commit after each task or logical group.
-   Stop at any checkpoint to validate story independently.
-   Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence.
