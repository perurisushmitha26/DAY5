from fastapi import FastAPI

from app.database import Base, engine
from app import models
from app.routes import router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AI Chat Application",
    description="Task 1 and Task 2 - Chat Persistence and Streaming",
    version="1.0.0"
)
app.include_router(router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "AI Chat Application is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
