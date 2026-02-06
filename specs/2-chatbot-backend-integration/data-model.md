# Data Model: Chatbot Feature

**Date**: 2026-02-05

This document outlines the new database schema additions required for the chatbot conversation history. These tables will be added to the existing PostgreSQL database.

## New Tables

### 1. `conversations`

Stores a record of each chat session initiated by a user.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique identifier for the conversation. |
| `user_id` | `VARCHAR` | `REFERENCES users(id)` | The ID of the user who started the conversation. |
| `created_at` | `TIMESTAMP` | `DEFAULT now()` | Timestamp when the conversation was created. |

**Indexes**:
- An index will be created on the `user_id` column to optimize fetching a user's conversation history.

### 2. `messages`

Stores individual messages within each conversation.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `SERIAL` | `PRIMARY KEY` | Unique identifier for the message. |
| `conversation_id` | `INT` | `REFERENCES conversations(id)` | The conversation this message belongs to. |
| `role` | `VARCHAR` | `NOT NULL` | The sender of the message. Either 'user' or 'assistant'. |
| `content` | `TEXT` | `NOT NULL` | The text content of the message. |
| `created_at` | `TIMESTAMP` | `DEFAULT now()` | Timestamp when the message was sent. |

**Indexes**:
- An index will be created on the `conversation_id` column to quickly retrieve all messages for a given conversation.
