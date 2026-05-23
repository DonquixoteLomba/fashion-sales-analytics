from contextlib import asynccontextmanager

from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, Depends

from fastapi.middleware.cors import (
    CORSMiddleware
)

from sqlalchemy.orm import Session
from sqlalchemy import text

from app.db.session import get_db

from app.db.base import Base

from app.db.session import engine

from app import models

from app.api.routes.sales import (
    router as sales_router
)

from app.api.routes.analytics import (
    router as analytics_router
)

from app.api.routes.forecast import (
    router as forecast_router
)

from app.api.routes.events import (
    router as events_router
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(

    title="Fashion Sales Analytics",

    description="""
    AI-powered BI platform
    for retail sales analytics,
    forecasting,
    and event analysis.
    """,

    version="1.0.0",

    lifespan=lifespan
)


app.add_middleware(

    CORSMiddleware,

    allow_origins=[

        "http://localhost",

        "http://localhost:3000",

        "http://localhost:5173",

        "http://127.0.0.1:3000",

        "http://127.0.0.1:5173",
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


app.include_router(
    sales_router
)

app.include_router(
    analytics_router
)

app.include_router(
    forecast_router
)

app.include_router(
    events_router
)


@app.get("/")
def root():

    return {

        "service":
            "Fashion Sales Analytics API",

        "status":
            "running"
    }


@app.get("/health")
def healthcheck(db: Session = Depends(get_db)):

    try:
        db.execute(text("SELECT 1"))
        db_status = "ok"
    except Exception:
        db_status = "error"

    return {
        "status": "ok" if db_status == "ok" else "degraded",
        "db": db_status
    }