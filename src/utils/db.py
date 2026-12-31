from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from src.utils.settings import settings

engine = create_engine(settings.DB_CONNECTION)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()
def get_db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()