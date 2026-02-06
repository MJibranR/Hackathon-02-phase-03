---
title: Todo App Backend
emoji: 📝
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# Todo App Backend

FastAPI backend for the Todo App with AI chatbot integration using Google Gemini.

## Features
- Task management API
- AI-powered chatbot using Google Gemini
- User authentication
- PostgreSQL database integration

## Environment Variables Required
- `DATABASE_URL` - PostgreSQL connection string
- `BETTER_AUTH_SECRET` - JWT secret key
- `GEMINI_API_KEY` - Google Gemini API key

## Running Locally
```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 7860
```