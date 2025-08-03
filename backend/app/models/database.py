from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from app.core.config import settings

# Create database engine
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    scans = relationship("Scan", back_populates="user")

class GroceryItem(Base):
    __tablename__ = "grocery_items"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    category = Column(String, index=True)
    brand = Column(String, index=True)
    description = Column(Text)
    average_price = Column(Float)
    unit = Column(String)  # kg, pieces, liters, etc.
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Scan(Base):
    __tablename__ = "scans"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    image_path = Column(String)
    scan_date = Column(DateTime, default=datetime.utcnow)
    total_items = Column(Integer, default=0)
    total_price = Column(Float, default=0.0)
    confidence_score = Column(Float, default=0.0)
    store_name = Column(String, nullable=True)
    location = Column(String, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="scans")
    detected_items = relationship("DetectedItem", back_populates="scan")

class DetectedItem(Base):
    __tablename__ = "detected_items"
    
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id"))
    item_name = Column(String, index=True)
    detected_price = Column(Float)
    confidence_score = Column(Float)
    bounding_box = Column(String)  # JSON string of coordinates
    ocr_text = Column(Text, nullable=True)
    category = Column(String, index=True)
    brand = Column(String, index=True)
    
    # Relationships
    scan = relationship("Scan", back_populates="detected_items")

class PriceHistory(Base):
    __tablename__ = "price_history"
    
    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("grocery_items.id"))
    price = Column(Float)
    store_name = Column(String, index=True)
    location = Column(String, index=True)
    date_recorded = Column(DateTime, default=datetime.utcnow)
    source = Column(String)  # scan, manual, api, etc.

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 