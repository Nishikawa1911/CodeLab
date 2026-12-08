"""
Дерекқормен байланыс орнату: SQLAlchemy Engine, Session фабрикасы және Base класы.
"""
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings

# echo=settings.DEBUG — дамыту кезінде барлық SQL сұраныстарын консольге шығарады
engine = create_engine(
    settings.database_url,
    echo=False,
    pool_pre_ping=True,  # байланыс үзілген болса, автоматты қайта қосылу
    future=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)


class Base(DeclarativeBase):
    """Барлық SQLAlchemy модельдері осы класстан мұрагерленеді."""

    pass


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency: әр сұраныс үшін жаңа дерекқор сессиясын ашады
    және сұраныс аяқталғанда автоматты жабады.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
