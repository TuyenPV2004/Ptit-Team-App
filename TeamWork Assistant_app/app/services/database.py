from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import os

# Load biến môi trường từ .env
load_dotenv()

# Lấy URL kết nối từ .env
DATABASE_URL = os.getenv("DATABASE_URL")

# Tạo engine SQLAlchemy
engine = create_engine(DATABASE_URL)

# Tạo Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base cho các model
Base = declarative_base()

# Dependency cho FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
