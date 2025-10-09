from sqlalchemy import Column, Integer, String, Float, DateTime, Date, Text, ForeignKey, CheckConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .db import Base


class Farmer(Base):
    __tablename__ = "farmer"

    farmer_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    location = Column(String(100))
    contact_no = Column(String(15))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    soil_data = relationship("SoilData", back_populates="farmer", cascade="all, delete-orphan")


class SoilData(Base):
    __tablename__ = "soildata"

    soil_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    farmer_id = Column(Integer, ForeignKey("farmer.farmer_id", ondelete="CASCADE"), nullable=False, index=True)
    soil_type = Column(String(50), nullable=False)
    ph_value = Column(Float, nullable=False)
    temperature = Column(Float, nullable=False)
    humidity = Column(Float, nullable=False)
    rainfall = Column(Float, nullable=False)
    season = Column(String(50), nullable=False)
    entry_date = Column(Date, server_default=func.current_date())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Constraints
    __table_args__ = (
        CheckConstraint('ph_value >= 0 AND ph_value <= 14', name='check_ph_range'),
        CheckConstraint('humidity >= 0 AND humidity <= 100', name='check_humidity_range'),
        CheckConstraint('rainfall >= 0', name='check_rainfall_positive'),
    )
    
    # Relationships
    farmer = relationship("Farmer", back_populates="soil_data")
    crop_recommendations = relationship("CropRecommendation", back_populates="soil_data", cascade="all, delete-orphan")


class CropInfo(Base):
    __tablename__ = "cropinfo"

    crop_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    crop_name = Column(String(100), unique=True, nullable=False, index=True)
    ideal_ph_min = Column(Float, nullable=False)
    ideal_ph_max = Column(Float, nullable=False)
    ideal_temp_min = Column(Float, nullable=False)
    ideal_temp_max = Column(Float, nullable=False)
    soil_type = Column(String(50), nullable=False, index=True)
    season = Column(String(50), nullable=False, index=True)
    water_requirements = Column(String(50))
    growth_period_days = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    crop_recommendations = relationship("CropRecommendation", back_populates="crop_info")


class Fertilizer(Base):
    __tablename__ = "fertilizer"

    fert_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    fert_name = Column(String(100), unique=True, nullable=False, index=True)
    nitrogen_ratio = Column(Float, nullable=False)
    phosphorus_ratio = Column(Float, nullable=False)
    potassium_ratio = Column(Float, nullable=False)
    description = Column(Text)
    application_method = Column(String(100))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Constraints
    __table_args__ = (
        CheckConstraint('nitrogen_ratio >= 0', name='check_nitrogen_positive'),
        CheckConstraint('phosphorus_ratio >= 0', name='check_phosphorus_positive'),
        CheckConstraint('potassium_ratio >= 0', name='check_potassium_positive'),
    )


class CropRecommendation(Base):
    __tablename__ = "croprecommendation"

    rec_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    soil_id = Column(Integer, ForeignKey("soildata.soil_id", ondelete="CASCADE"), nullable=False, index=True)
    crop_name = Column(String(100), ForeignKey("cropinfo.crop_name", ondelete="CASCADE"), nullable=False, index=True)
    fertilizer = Column(String(100))
    irrigation_method = Column(String(100))
    yield_prediction = Column(Float)
    confidence_score = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Constraints
    __table_args__ = (
        CheckConstraint('yield_prediction >= 0 AND yield_prediction <= 100', name='check_yield_range'),
        CheckConstraint('confidence_score >= 0 AND confidence_score <= 1', name='check_confidence_range'),
    )
    
    # Relationships
    soil_data = relationship("SoilData", back_populates="crop_recommendations")
    crop_info = relationship("CropInfo", back_populates="crop_recommendations")


class LogTable(Base):
    __tablename__ = "logtable"

    log_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    action = Column(String(255), nullable=False)
    table_name = Column(String(50))
    record_id = Column(Integer)
    log_time = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    details = Column(Text)  # JSON stored as text for SQLite compatibility


class CropVariety(Base):
    __tablename__ = "cropvariety"

    variety_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    crop_name = Column(String(100), index=True, nullable=False)
    variety_name = Column(String(150), index=True, nullable=False)
    maturity_days = Column(Integer)
    yield_range = Column(String(50))  # e.g., "2.5-3.5 t/acre"
    season = Column(String(50), index=True)  # Kharif/Rabi/Zaid/All
    region = Column(String(100))  # State/Agro-climatic region
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class WeatherStation(Base):
    __tablename__ = "weatherstation"

    station_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    state = Column(String(100), index=True)
    lat = Column(Float)
    lon = Column(Float)
    elevation_m = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class WeatherNorms(Base):
    __tablename__ = "weathernorms"

    norm_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    station_id = Column(Integer, ForeignKey("weatherstation.station_id", ondelete="CASCADE"), index=True, nullable=False)
    month = Column(String(10), index=True)  # Jan..Dec
    tmin_avg = Column(Float)
    tmax_avg = Column(Float)
    rainfall_avg_mm = Column(Float)
    humidity_avg = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class CropDataset(Base):
    __tablename__ = "cropdataset"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    crop_name = Column(String(120), index=True, nullable=False)
    crop_year = Column(Integer, index=True)
    season = Column(String(50), index=True)
    state = Column(String(100), index=True)
    area = Column(Float)
    production = Column(Float)
    annual_rainfall = Column(Float)
    fertilizer = Column(Float)
    pesticide = Column(Float)
    yield_value = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


