from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from jira_assistent.backend.app.api.routes import router as api_router
from jira_assistent.backend.app.api.employee_routes import router as employee_router
from jira_assistent.backend.app.database import create_tables

# Create tables on startup
create_tables()

app = FastAPI(title="jira-assistent API")

# Basic CORS for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
app.include_router(employee_router)


@app.get("/")
def read_root():
    return {"status": "ok"}


