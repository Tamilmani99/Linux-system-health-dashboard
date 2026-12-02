from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.middleware.sessions import SessionMiddleware

from pathlib import Path
from fastapi.staticfiles import StaticFiles

from app.password_utils import verify_password

import asyncio
import os
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from app.database import (
    get_connection,
    get_metric_history,
    initialize_database,
    save_metrics,
)
from app.monitor import get_running_processes, get_system_metrics

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

class LoginRequest(BaseModel):
    username: str
    password: str

async def metrics_history_worker():
    """Save system metrics periodically."""

    interval = int(os.getenv("DATABASE_SAVE_INTERVAL", "30"))

    while True:
        try:
            metrics = get_system_metrics()
            save_metrics(metrics)
        except Exception as error:
            print(f"Metric history error: {error}")

        await asyncio.sleep(interval)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()

    worker = asyncio.create_task(metrics_history_worker())

    try:
        yield
    finally:
        worker.cancel()

        try:
            await worker
        except asyncio.CancelledError:
            pass


app = FastAPI(
    title="Linux System Health Dashboard API",
    description="A lightweight Linux system monitoring API.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET"),
    session_cookie="health_dashboard_session",
    max_age=60 * 60 * 8,
    same_site="lax",
    https_only=False,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

def require_authentication(request: Request):
    if not request.session.get("authenticated"):
        raise HTTPException(
            status_code=401,
            detail="Authentication required",
        )

@app.post("/api/login")
def login(credentials: LoginRequest, request: Request):
    configured_username = os.getenv("AUTH_USERNAME")
    configured_password_hash = os.getenv("AUTH_PASSWORD_HASH")

    if not configured_username or not configured_password_hash:
        raise HTTPException(
            status_code=500,
            detail="Authentication is not configured",
        )

    if credentials.username != configured_username:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
        )

    if not verify_password(
        credentials.password,
        configured_password_hash,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password",
        )

    request.session["authenticated"] = True
    request.session["username"] = configured_username

    return {
        "authenticated": True,
        "username": configured_username,
    }

@app.post("/api/logout")
def logout(request: Request):
    request.session.clear()

    return {
        "authenticated": False,
    }


@app.get("/api/auth/status")
def authentication_status(request: Request):
    authenticated = bool(request.session.get("authenticated"))

    return {
        "authenticated": authenticated,
        "username": request.session.get("username"),
    }

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Linux System Health Dashboard",
    }


@app.get("/api/metrics")
def system_metrics(request: Request):
    require_authentication(request)

    return get_system_metrics()


@app.get("/api/processes")
def running_processes(request: Request):
    require_authentication(request)

    return {
        "processes": get_running_processes()
    }


@app.get("/api/history")
def metric_history(request: Request):
    require_authentication(request)
    try:
        return {
            "history": get_metric_history()
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve metric history",
        )


@app.get("/api/database/health")
def database_health(request: Request):
    require_authentication(request)
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()

        return {
            "status": "connected",
            "database": "health_dashboard",
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable",
        )

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"

if FRONTEND_DIST.exists():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")