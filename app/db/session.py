from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import get_settings

SessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)

_engine = None


def get_engine():
    global _engine
    if _engine is not None:
        return _engine

    settings = get_settings()
    database_url = settings.require_database_url()
    if not database_url:
        raise RuntimeError(
            "DATABASE_URL is not set. Create a .env file or export DATABASE_URL."
        )

    _engine = create_engine(database_url, pool_pre_ping=True)
    return _engine


def get_db():
    db = SessionLocal(bind=get_engine())
    try:
        yield db
    finally:
        db.close()
