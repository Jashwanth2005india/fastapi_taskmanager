from sqlalchemy import Column, Integer, String, Integer, DateTime, Boolean
from src.utils.db import Base

class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    username = Column(String(50), unique=True, nullable=False)
    hash_password = Column(String(255), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    