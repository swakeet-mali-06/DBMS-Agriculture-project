from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from sqlalchemy.sql import func
from .db import Base


class FarmerEntry(Base):
    __tablename__ = "farmer_entries"

    id = Column(Integer, primary_key=True, index=True)
    soil_type = Column(String, index=True)
    soil_ph = Column(Float)
    temperature_c = Column(Float)
    humidity_percent = Column(Float)
    rainfall_mm_per_month = Column(Float)
    season = Column(String, index=True)
    location = Column(String, nullable=True)
    analysis = Column(JSON)
    recommendations = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


