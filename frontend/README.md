# AI Chat Application

## Technologies
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Google Gemini

## Installation

pip install -r requirements.txt

## Run application

uvicorn app.main:app --reload

## Swagger documentation

http://127.0.0.1:8000/docs

## Database tables

- sessions
- messages

## API Endpoints

POST /sessions
GET /sessions/{id}/messages
DELETE /sessions/{id}