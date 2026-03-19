from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.middleware import LocalEnvMiddleware
from app.routers import boards, columns, tasks, users

app = FastAPI(
    title="Tasker API",
    description="API для системы управления проектами (Jira/Trello-подобная)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

settings = get_settings()
origins = [o.strip() for o in settings.cors_origins.split(",")] if settings.cors_origins else ["*"]

app.add_middleware(LocalEnvMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(boards.router, prefix="/api/boards", tags=["Boards"])
app.include_router(columns.router, prefix="/api/boards", tags=["Columns"])
app.include_router(tasks.router, prefix="/api", tags=["Tasks"])


@app.get("/")
def root():
    return {
        "message": "Tasker API",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}
