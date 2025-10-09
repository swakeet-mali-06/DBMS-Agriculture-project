#!/usr/bin/env python3
"""
Database initialization script for Smart Agriculture Application
Creates tables, inserts sample data, and sets up stored procedures
"""

import os
import sys
from pathlib import Path

# Add the app directory to Python path
sys.path.append(str(Path(__file__).parent / "app"))

from app.db import create_tables, engine
from app.models import Farmer, SoilData, CropInfo, Fertilizer, CropRecommendation, LogTable, CropVariety, CropDataset
from app.services.database_operations import DatabaseOperations
from app.schemas import FarmerCreate, SoilDataCreate, CropRecommendationCreate
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext
import json
import csv

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def import_crops_from_csv(db, csv_path: Path):
    """Import useful fields from crop_yield.csv into CropInfo and CropVariety.
    The CSV may have varying headers; we try to map common names.
    Supported headers (case-insensitive):
      crop, crop_name, variety, variety_name, season, soil_type, ideal_ph_min, ideal_ph_max,
      ideal_temp_min, ideal_temp_max, maturity_days, yield, yield_range, region, notes
    """
    if not csv_path.exists():
        print(f"ℹ️ crop CSV not found at {csv_path}, skipping import")
        return

    print(f"📥 Importing crop data from {csv_path.name} ...")
    inserted_info = 0
    inserted_var = 0
    with csv_path.open("r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Normalize keys
            r = { (k or '').strip().lower(): (v or '').strip() for k, v in row.items() }
            crop_name = r.get('crop') or r.get('crop_name')
            if not crop_name:
                continue
            # Map common fields
            season = r.get('season') or r.get('crop_season') or ''
            soil_type = r.get('soil_type') or ''
            try:
                ph_min = float(r.get('ideal_ph_min') or r.get('ph_min') or '') if (r.get('ideal_ph_min') or r.get('ph_min')) else None
            except ValueError:
                ph_min = None
            try:
                ph_max = float(r.get('ideal_ph_max') or r.get('ph_max') or '') if (r.get('ideal_ph_max') or r.get('ph_max')) else None
            except ValueError:
                ph_max = None
            try:
                tmin = float(r.get('ideal_temp_min') or r.get('temp_min') or '') if (r.get('ideal_temp_min') or r.get('temp_min')) else None
            except ValueError:
                tmin = None
            try:
                tmax = float(r.get('ideal_temp_max') or r.get('temp_max') or '') if (r.get('ideal_temp_max') or r.get('temp_max')) else None
            except ValueError:
                tmax = None

            # Insert/Upsert into CropInfo if we have enough to be useful
            if ph_min is not None and ph_max is not None and tmin is not None and tmax is not None and soil_type and season:
                exists = db.query(CropInfo).filter(
                    CropInfo.crop_name == crop_name,
                    CropInfo.soil_type == soil_type,
                    CropInfo.season == season
                ).first()
                if not exists:
                    db.add(CropInfo(
                        crop_name=crop_name,
                        ideal_ph_min=ph_min,
                        ideal_ph_max=ph_max,
                        ideal_temp_min=tmin,
                        ideal_temp_max=tmax,
                        soil_type=soil_type,
                        season=season,
                        water_requirements=None,
                        growth_period_days=None
                    ))
                    inserted_info += 1

            # Crop variety info
            variety = r.get('variety') or r.get('variety_name')
            maturity_days = r.get('maturity_days') or r.get('duration_days') or ''
            try:
                maturity_days = int(float(maturity_days)) if maturity_days else None
            except ValueError:
                maturity_days = None
            yield_range = r.get('yield_range') or r.get('yield') or ''
            region = r.get('region') or r.get('state') or ''
            notes = r.get('notes') or ''
            if variety:
                exists_v = db.query(CropVariety).filter(
                    CropVariety.crop_name == crop_name,
                    CropVariety.variety_name == variety
                ).first()
                if not exists_v:
                    db.add(CropVariety(
                        crop_name=crop_name,
                        variety_name=variety,
                        maturity_days=maturity_days,
                        yield_range=yield_range,
                        season=season,
                        region=region,
                        notes=notes
                    ))
                    inserted_var += 1

    db.commit()
    print(f"✅ Imported: {inserted_info} crop info rows, {inserted_var} varieties")

def import_crop_dataset(db, csv_path: Path):
    """Import rows from crop_yield.csv into CropDataset for complete reference.
    Expected headers: Crop,Crop_Year,Season,State,Area,Production,Annual_Rainfall,Fertilizer,Pesticide,Yield
    """
    if not csv_path.exists():
        print(f"ℹ️ crop CSV not found at {csv_path}, skipping dataset import")
        return
    print("📥 Importing full crop dataset (for analytics)…")
    inserted = 0
    with csv_path.open("r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                db.add(CropDataset(
                    crop_name=(row.get('Crop') or '').strip(),
                    crop_year=int(float(row.get('Crop_Year'))) if row.get('Crop_Year') else None,
                    season=(row.get('Season') or '').strip(),
                    state=(row.get('State') or '').strip(),
                    area=float(row.get('Area')) if row.get('Area') else None,
                    production=float(row.get('Production')) if row.get('Production') else None,
                    annual_rainfall=float(row.get('Annual_Rainfall')) if row.get('Annual_Rainfall') else None,
                    fertilizer=float(row.get('Fertilizer')) if row.get('Fertilizer') else None,
                    pesticide=float(row.get('Pesticide')) if row.get('Pesticide') else None,
                    yield_value=float(row.get('Yield')) if row.get('Yield') else None,
                ))
                inserted += 1
            except Exception:
                # skip bad rows
                pass
    db.commit()
    print(f"✅ Imported dataset rows: {inserted}")

def init_database():
    """Initialize the database with tables and sample data"""
    print("🌱 Initializing Smart Agriculture Database...")
    
    # Create tables
    print("📋 Creating database tables...")
    create_tables()
    print("✅ Database tables created successfully")
    
    # Create session
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    db_ops = DatabaseOperations(db)
    
    try:
        # Check if data already exists
        existing_farmers = db.query(Farmer).count()
        if existing_farmers > 0:
            print("📊 Database already contains data. Skipping sample data insertion.")
        else:
            print("👥 Creating sample farmers...")
            # Create sample farmers
            sample_farmers = [
                FarmerCreate(
                    name="John Smith",
                    email="john.smith@email.com",
                    password="password123",
                    location="Punjab, India",
                    contact_no="+91-9876543210"
                ),
                FarmerCreate(
                    name="Maria Garcia",
                    email="maria.garcia@email.com", 
                    password="password123",
                    location="California, USA",
                    contact_no="+1-555-123-4567"
                ),
                FarmerCreate(
                    name="Ahmed Hassan",
                    email="ahmed.hassan@email.com",
                    password="password123", 
                    location="Cairo, Egypt",
                    contact_no="+20-123-456-789"
                )
            ]
            
            created_farmers = []
            for farmer_data in sample_farmers:
                farmer = db_ops.create_farmer(farmer_data)
                created_farmers.append(farmer)
                print(f"  ✅ Created farmer: {farmer.name}")
            
            print("🌾 Creating crop information...")
            # Create crop information
            sample_crops = [
                {
                    "crop_name": "Rice",
                    "ideal_ph_min": 5.5,
                    "ideal_ph_max": 7.0,
                    "ideal_temp_min": 20,
                    "ideal_temp_max": 35,
                    "soil_type": "Loamy",
                    "season": "Kharif",
                    "water_requirements": "High",
                    "growth_period_days": 120
                },
                {
                    "crop_name": "Wheat",
                    "ideal_ph_min": 6.0,
                    "ideal_ph_max": 7.5,
                    "ideal_temp_min": 15,
                    "ideal_temp_max": 25,
                    "soil_type": "Loamy",
                    "season": "Rabi",
                    "water_requirements": "Moderate",
                    "growth_period_days": 150
                },
                {
                    "crop_name": "Maize",
                    "ideal_ph_min": 5.8,
                    "ideal_ph_max": 7.2,
                    "ideal_temp_min": 18,
                    "ideal_temp_max": 30,
                    "soil_type": "Loamy",
                    "season": "Kharif",
                    "water_requirements": "Moderate",
                    "growth_period_days": 90
                },
                {
                    "crop_name": "Sugarcane",
                    "ideal_ph_min": 6.0,
                    "ideal_ph_max": 8.0,
                    "ideal_temp_min": 20,
                    "ideal_temp_max": 35,
                    "soil_type": "Clay",
                    "season": "Kharif",
                    "water_requirements": "High",
                    "growth_period_days": 365
                },
                {
                    "crop_name": "Cotton",
                    "ideal_ph_min": 5.5,
                    "ideal_ph_max": 8.0,
                    "ideal_temp_min": 20,
                    "ideal_temp_max": 35,
                    "soil_type": "Loamy",
                    "season": "Kharif",
                    "water_requirements": "Moderate",
                    "growth_period_days": 180
                },
                {
                    "crop_name": "Tomato",
                    "ideal_ph_min": 6.0,
                    "ideal_ph_max": 7.0,
                    "ideal_temp_min": 15,
                    "ideal_temp_max": 30,
                    "soil_type": "Loamy",
                    "season": "Zaid",
                    "water_requirements": "Moderate",
                    "growth_period_days": 90
                },
                {
                    "crop_name": "Potato",
                    "ideal_ph_min": 4.5,
                    "ideal_ph_max": 6.5,
                    "ideal_temp_min": 10,
                    "ideal_temp_max": 25,
                    "soil_type": "Sandy Loam",
                    "season": "Rabi",
                    "water_requirements": "Moderate",
                    "growth_period_days": 120
                },
                {
                    "crop_name": "Millets",
                    "ideal_ph_min": 6.0,
                    "ideal_ph_max": 8.0,
                    "ideal_temp_min": 20,
                    "ideal_temp_max": 40,
                    "soil_type": "Sandy",
                    "season": "Kharif",
                    "water_requirements": "Low",
                    "growth_period_days": 90
                }
            ]
            
            for crop_data in sample_crops:
                crop = CropInfo(**crop_data)
                db.add(crop)
                print(f"  ✅ Created crop: {crop.crop_name}")
            
            print("🧪 Creating fertilizer information...")
            # Create fertilizer information
            sample_fertilizers = [
                {
                    "fert_name": "NPK 4:2:1",
                    "nitrogen_ratio": 4.0,
                    "phosphorus_ratio": 2.0,
                    "potassium_ratio": 1.0,
                    "description": "Balanced fertilizer for rice cultivation",
                    "application_method": "Broadcast"
                },
                {
                    "fert_name": "NPK 3:2:1",
                    "nitrogen_ratio": 3.0,
                    "phosphorus_ratio": 2.0,
                    "potassium_ratio": 1.0,
                    "description": "Suitable for wheat and cereals",
                    "application_method": "Broadcast"
                },
                {
                    "fert_name": "NPK 2:1:1",
                    "nitrogen_ratio": 2.0,
                    "phosphorus_ratio": 1.0,
                    "potassium_ratio": 1.0,
                    "description": "General purpose fertilizer",
                    "application_method": "Broadcast"
                },
                {
                    "fert_name": "NPK 3:1:2",
                    "nitrogen_ratio": 3.0,
                    "phosphorus_ratio": 1.0,
                    "potassium_ratio": 2.0,
                    "description": "High potassium for sugarcane",
                    "application_method": "Broadcast"
                },
                {
                    "fert_name": "NPK 1:1:1",
                    "nitrogen_ratio": 1.0,
                    "phosphorus_ratio": 1.0,
                    "potassium_ratio": 1.0,
                    "description": "Balanced for vegetables",
                    "application_method": "Side dressing"
                },
                {
                    "fert_name": "Urea",
                    "nitrogen_ratio": 46.0,
                    "phosphorus_ratio": 0.0,
                    "potassium_ratio": 0.0,
                    "description": "High nitrogen fertilizer",
                    "application_method": "Top dressing"
                },
                {
                    "fert_name": "DAP",
                    "nitrogen_ratio": 18.0,
                    "phosphorus_ratio": 46.0,
                    "potassium_ratio": 0.0,
                    "description": "Diammonium phosphate",
                    "application_method": "Broadcast"
                },
                {
                    "fert_name": "MOP",
                    "nitrogen_ratio": 0.0,
                    "phosphorus_ratio": 0.0,
                    "potassium_ratio": 60.0,
                    "description": "Muriate of potash",
                    "application_method": "Broadcast"
                }
            ]
            
            for fert_data in sample_fertilizers:
                fertilizer = Fertilizer(**fert_data)
                db.add(fertilizer)
                print(f"  ✅ Created fertilizer: {fertilizer.fert_name}")
            
            print("🌱 Creating sample soil data...")
            # Create sample soil data
            sample_soil_data = [
                {
                    "farmer_id": 1,
                    "soil_type": "Loamy",
                    "ph_value": 6.8,
                    "temperature": 28,
                    "humidity": 65,
                    "rainfall": 200,
                    "season": "Kharif"
                },
                {
                    "farmer_id": 1,
                    "soil_type": "Clay Loam",
                    "ph_value": 7.2,
                    "temperature": 22,
                    "humidity": 70,
                    "rainfall": 150,
                    "season": "Rabi"
                },
                {
                    "farmer_id": 2,
                    "soil_type": "Sandy Loam",
                    "ph_value": 6.5,
                    "temperature": 30,
                    "humidity": 60,
                    "rainfall": 100,
                    "season": "Kharif"
                },
                {
                    "farmer_id": 3,
                    "soil_type": "Loamy",
                    "ph_value": 6.0,
                    "temperature": 25,
                    "humidity": 75,
                    "rainfall": 300,
                    "season": "Kharif"
                }
            ]
            
            created_soil_data = []
            for soil_data in sample_soil_data:
                soil_create = SoilDataCreate(**soil_data)
                soil_response = db_ops.create_soil_data(soil_create)
                created_soil_data.append(soil_response)
                print(f"  ✅ Created soil data for farmer {soil_response.farmer_id}")
            
            print("🌾 Creating sample crop recommendations...")
            # Create sample crop recommendations
            sample_recommendations = [
                {
                    "soil_id": created_soil_data[0].soil_id,
                    "crop_name": "Rice",
                    "fertilizer": "NPK 4:2:1",
                    "irrigation_method": "Flood irrigation",
                    "yield_prediction": 85.5,
                    "confidence_score": 0.9
                },
                {
                    "soil_id": created_soil_data[1].soil_id,
                    "crop_name": "Wheat",
                    "fertilizer": "NPK 3:2:1",
                    "irrigation_method": "Drip irrigation",
                    "yield_prediction": 78.2,
                    "confidence_score": 0.8
                },
                {
                    "soil_id": created_soil_data[2].soil_id,
                    "crop_name": "Maize",
                    "fertilizer": "NPK 2:1:1",
                    "irrigation_method": "Sprinkler irrigation",
                    "yield_prediction": 72.1,
                    "confidence_score": 0.7
                },
                {
                    "soil_id": created_soil_data[3].soil_id,
                    "crop_name": "Sugarcane",
                    "fertilizer": "NPK 3:1:2",
                    "irrigation_method": "Drip irrigation",
                    "yield_prediction": 88.3,
                    "confidence_score": 0.85
                }
            ]
            
            for rec_data in sample_recommendations:
                rec_create = CropRecommendationCreate(**rec_data)
                rec_response = db_ops.create_crop_recommendation(rec_create)
                print(f"  ✅ Created recommendation: {rec_response.crop_name}")
            
            # Commit initial seed
            db.commit()
            print("✅ Initial sample data created successfully!")

        # Attempt to import crop_yield.csv if present at repo root
        repo_root = Path(__file__).resolve().parents[1]
        csv_path = repo_root / "crop_yield.csv"
        import_crops_from_csv(db, csv_path)
        import_crop_dataset(db, csv_path)
        
        # Display summary
        print("\n📊 Database Summary:")
        print(f"  👥 Farmers: {db.query(Farmer).count()}")
        print(f"  🌱 Crops (CropInfo rows): {db.query(CropInfo).count()}")
        print(f"  🌾 Varieties: {db.query(CropVariety).count()}")
        print(f"  🧪 Fertilizers: {db.query(Fertilizer).count()}")
        print(f"  🌍 Soil Data: {db.query(SoilData).count()}")
        print(f"  📈 Recommendations: {db.query(CropRecommendation).count()}")
        
    except Exception as e:
        print(f"❌ Error initializing database: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
