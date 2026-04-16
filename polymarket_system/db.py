from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from polymarket_system.config import get_settings


class Base(DeclarativeBase):
    pass


settings = get_settings()
engine = create_engine(settings.database_url, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db() -> None:
    from polymarket_system.models import MarketSnapshot, OrderRecord, FillRecord, FeatureRecord, PnLRecord

    Base.metadata.create_all(bind=engine)
