from pathlib import Path
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# =========================
# BASE PATH
# =========================

BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent.parent.parent
)

DB_PATH = BASE_DIR / "app.db"

# =========================
# DATABASE URL
# =========================

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    f"sqlite:///{DB_PATH}"
)

# =========================
# ENGINE CONFIG
# =========================

engine_kwargs = {
    "future": True,
    "pool_pre_ping": True,
}

# SQLite specific
if DATABASE_URL.startswith("sqlite"):

    engine_kwargs["connect_args"] = {
        "check_same_thread": False
    }

# =========================
# ENGINE
# =========================

engine = create_engine(
    DATABASE_URL,
    **engine_kwargs
)

# =========================
# SESSION
# =========================

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# =========================
# DEPENDENCY
# =========================

def get_db():

    db = SessionLocal()

    try:

        yield db

    except Exception:

        db.rollback()

        raise

    finally:

        db.close()