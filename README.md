AI Chat Application – Week 5 Day 5

Project Overview

This project is an AI-powered chat application developed using FastAPI, Google Gemini API, PostgreSQL and HTML, CSS and JavaScript.

The application supports multiple chat sessions, streaming AI responses, conversation history, API-key authentication, rate limiting and usage tracking.

Architecture

The application contains three main components:

1. Frontend: HTML, CSS and JavaScript provide the chat interface and display streaming responses.
2. Backend: FastAPI handles API requests, authentication, session management and Gemini integration.
3. Database: PostgreSQL stores chat sessions, messages, request logs and usage information.

Technology Stack

- Python
- FastAPI
- Google Gemini API
- PostgreSQL
- SQLAlchemy
- HTML
- CSS
- JavaScript
- Pytest

Project Structure

DAY5/
├── app/
│ ├── main.py
│ ├── database.py
│ ├── models.py
│ ├── schemas.py
│ ├── auth.py
│ ├── routes.py
│ └── rate_limit.py
├── frontend/
│ ├── index.html
│ ├── style.css
│ └── script.js
├── tests/
│ ├── conftest.py
│ └── test_api.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md

Setup Instructions

1. Clone the repository

git clone YOUR_GITHUB_REPOSITORY_URL
cd DAY5

2. Create a virtual environment

python -m venv venv

Activate it on Windows:

venv\Scripts\activate

3. Install dependencies

pip install -r requirements.txt

4. Configure environment variables

Create a ".env" file using ".env.example" as a reference.

Configure:

- DATABASE_URL
- API_KEYS
- GEMINI_API_KEY
- HISTORY_WINDOW_MESSAGES
- RATE_LIMIT_PER_MINUTE

Never upload your actual ".env" file to GitHub.

5. Start the backend

uvicorn app.main:app --reload

6. Open Swagger

Visit:

http://127.0.0.1:8000/docs

7. Open the frontend

Open "frontend/index.html" in your browser or serve the frontend using a local HTTP server.

API Endpoints

Method| Endpoint| Description
POST| "/sessions"| Create a chat session
GET| "/sessions/{session_id}/messages"| Retrieve chat history
DELETE| "/sessions/{session_id}"| Delete a session
POST| "/sessions/{session_id}/chat"| Send a message and stream AI response
GET| "/sessions/{session_id}/usage"| Retrieve usage information
GET| "/health"| Health check

All protected endpoints require the "X-API-Key" header.

Running Tests

Run the tests:

pytest -v

Run tests with coverage:

pytest --cov=app --cov-report=term-missing

Generate an HTML coverage report:

pytest --cov=app --cov-report=html

Open "htmlcov/index.html" to view the report.

The assessment target is at least 80% coverage.

Features

- API-key authentication
- Multiple chat sessions
- Streaming AI responses
- Conversation history
- Rate limiting
- Usage tracking
- Error handling
- Automated tests

Demo

The five-minute demonstration includes:

1. Creating a new session.
2. Sending a message to the AI.
3. Displaying the streamed response.
4. Reloading previous chat history.
5. Demonstrating rate limiting.
6. Showing the usage report.

LLM Failure Handling

If the Gemini API is unavailable, the backend should handle the exception, retry temporary failures where configured, and return a clear error response rather than crashing.

Cost Control

The application controls costs through:

- Limiting requests per minute.
- Restricting conversation history.
- Tracking token usage.
- Limiting input and output token counts.
- Monitoring API usage.

Security

- API keys are stored in environment variables.
- API keys are not hardcoded in frontend source code.
- Protected endpoints require authentication.
- ".env" is excluded from Git.

Author

Week 5 – Day 5 LLM Application Development Assessment.
