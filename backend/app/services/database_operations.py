"""
Database operations service for Smart Agriculture Application
Handles complex database queries, stored procedures, and data analysis
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import text, func
from ..models import Farmer, SoilData, CropInfo, Fertilizer, CropRecommendation, LogTable
from ..schemas import (
    FarmerCreate, FarmerResponse, SoilDataCreate, SoilDataResponse,
    CropInfoResponse, FertilizerResponse, CropRecommendationCreate,
    CropRecommendationResponse, FarmerAnalysisHistory, FarmerDashboardSummary
)
from passlib.context import CryptContext
import json

# Password hashing
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


class DatabaseOperations:
    def __init__(self, db: Session):
        self.db = db

    # Farmer operations
    def create_farmer(self, farmer: FarmerCreate) -> FarmerResponse:
        """Create a new farmer with hashed password"""
        hashed_password = pwd_context.hash(farmer.password)
        
        db_farmer = Farmer(
            name=farmer.name,
            email=farmer.email,
            password=hashed_password,
            location=farmer.location,
            contact_no=farmer.contact_no
        )
        
        self.db.add(db_farmer)
        self.db.commit()
        self.db.refresh(db_farmer)
        
        return FarmerResponse.from_orm(db_farmer)

    def get_farmer_by_email(self, email: str) -> Optional[Farmer]:
        """Get farmer by email"""
        return self.db.query(Farmer).filter(Farmer.email == email).first()

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password"""
        return pwd_context.verify(plain_password, hashed_password)

    def get_farmer_by_id(self, farmer_id: int) -> Optional[FarmerResponse]:
        """Get farmer by ID"""
        farmer = self.db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
        if farmer:
            return FarmerResponse.from_orm(farmer)
        return None

    # Soil data operations
    def create_soil_data(self, soil_data: SoilDataCreate) -> SoilDataResponse:
        """Create new soil data entry"""
        db_soil = SoilData(**soil_data.dict())
        self.db.add(db_soil)
        self.db.commit()
        self.db.refresh(db_soil)
        return SoilDataResponse.from_orm(db_soil)

    def get_soil_data_by_farmer(self, farmer_id: int, limit: int = 10) -> List[SoilDataResponse]:
        """Get soil data for a specific farmer"""
        soil_data = self.db.query(SoilData).filter(
            SoilData.farmer_id == farmer_id
        ).order_by(SoilData.entry_date.desc()).limit(limit).all()
        
        return [SoilDataResponse.from_orm(soil) for soil in soil_data]

    def get_soil_data_by_id(self, soil_id: int) -> Optional[SoilDataResponse]:
        """Get soil data by ID"""
        soil = self.db.query(SoilData).filter(SoilData.soil_id == soil_id).first()
        if soil:
            return SoilDataResponse.from_orm(soil)
        return None

    # Crop info operations
    def get_all_crops(self) -> List[CropInfoResponse]:
        """Get all crop information"""
        crops = self.db.query(CropInfo).all()
        return [CropInfoResponse.from_orm(crop) for crop in crops]

    def get_crops_by_conditions(self, ph: float, temp: float, soil_type: str, season: str) -> List[CropInfoResponse]:
        """Get crops matching specific conditions"""
        crops = self.db.query(CropInfo).filter(
            CropInfo.ideal_ph_min <= ph,
            CropInfo.ideal_ph_max >= ph,
            CropInfo.ideal_temp_min <= temp,
            CropInfo.ideal_temp_max >= temp,
            CropInfo.soil_type == soil_type,
            CropInfo.season == season
        ).all()
        
        return [CropInfoResponse.from_orm(crop) for crop in crops]

    # Fertilizer operations
    def get_all_fertilizers(self) -> List[FertilizerResponse]:
        """Get all fertilizer information"""
        fertilizers = self.db.query(Fertilizer).all()
        return [FertilizerResponse.from_orm(fert) for fert in fertilizers]

    def get_fertilizer_by_crop(self, crop_name: str) -> List[FertilizerResponse]:
        """Get fertilizer recommendations for a specific crop"""
        # This is a simplified version - in practice, you'd have a more complex matching algorithm
        fertilizers = self.db.query(Fertilizer).all()
        return [FertilizerResponse.from_orm(fert) for fert in fertilizers]

    # Crop recommendation operations
    def create_crop_recommendation(self, recommendation: CropRecommendationCreate) -> CropRecommendationResponse:
        """Create a new crop recommendation"""
        db_rec = CropRecommendation(**recommendation.dict())
        self.db.add(db_rec)
        self.db.commit()
        self.db.refresh(db_rec)
        return CropRecommendationResponse.from_orm(db_rec)

    def get_recommendations_by_soil_id(self, soil_id: int) -> List[CropRecommendationResponse]:
        """Get crop recommendations for a specific soil analysis"""
        recommendations = self.db.query(CropRecommendation).filter(
            CropRecommendation.soil_id == soil_id
        ).all()
        
        return [CropRecommendationResponse.from_orm(rec) for rec in recommendations]

    def get_all_recommendations(self, limit: int = 50) -> List[CropRecommendationResponse]:
        """Get all crop recommendations"""
        recommendations = self.db.query(CropRecommendation).order_by(
            CropRecommendation.created_at.desc()
        ).limit(limit).all()
        
        return [CropRecommendationResponse.from_orm(rec) for rec in recommendations]

    # Stored procedure calls (MySQL specific)
    def call_recommend_crop_procedure(self, ph: float, temp: float, soil_type: str, season: str) -> List[Dict]:
        """Call the RecommendCrop stored procedure"""
        try:
            result = self.db.execute(
                text("CALL RecommendCrop(:ph, :temp, :soil_type, :season)"),
                {"ph": ph, "temp": temp, "soil_type": soil_type, "season": season}
            )
            return [dict(row) for row in result]
        except Exception as e:
            # Fallback to regular query if stored procedure not available
            return self._fallback_crop_recommendation(ph, temp, soil_type, season)

    def call_fertilizer_recommendation_procedure(self, crop_name: str) -> List[Dict]:
        """Call the GetFertilizerRecommendation stored procedure"""
        try:
            result = self.db.execute(
                text("CALL GetFertilizerRecommendation(:crop_name)"),
                {"crop_name": crop_name}
            )
            return [dict(row) for row in result]
        except Exception as e:
            # Fallback to regular query
            return self._fallback_fertilizer_recommendation(crop_name)

    def call_yield_prediction_procedure(self, ph: float, temp: float, humidity: float, rainfall: float, soil_type: str) -> float:
        """Call the CalculateYieldPrediction stored procedure"""
        try:
            result = self.db.execute(
                text("CALL CalculateYieldPrediction(:ph, :temp, :humidity, :rainfall, :soil_type, @yield_pred)"),
                {"ph": ph, "temp": temp, "humidity": humidity, "rainfall": rainfall, "soil_type": soil_type}
            )
            yield_result = self.db.execute(text("SELECT @yield_pred as yield_prediction")).fetchone()
            return yield_result[0] if yield_result else 0.0
        except Exception as e:
            # Fallback to regular calculation
            return self._fallback_yield_calculation(ph, temp, humidity, rainfall, soil_type)

    def call_farmer_history_procedure(self, farmer_id: int, limit: int = 10) -> List[Dict]:
        """Call the GetFarmerAnalysisHistory stored procedure"""
        try:
            result = self.db.execute(
                text("CALL GetFarmerAnalysisHistory(:farmer_id, :limit)"),
                {"farmer_id": farmer_id, "limit": limit}
            )
            return [dict(row) for row in result]
        except Exception as e:
            # Fallback to regular query
            return self._fallback_farmer_history(farmer_id, limit)

    # Fallback methods for when stored procedures are not available
    def _fallback_crop_recommendation(self, ph: float, temp: float, soil_type: str, season: str) -> List[Dict]:
        """Fallback crop recommendation using regular queries"""
        crops = self.get_crops_by_conditions(ph, temp, soil_type, season)
        return [
            {
                "crop_name": crop.crop_name,
                "season": crop.season,
                "soil_type": crop.soil_type,
                "ideal_ph_min": crop.ideal_ph_min,
                "ideal_ph_max": crop.ideal_ph_max,
                "ideal_temp_min": crop.ideal_temp_min,
                "ideal_temp_max": crop.ideal_temp_max,
                "match_quality": "Good Match"
            }
            for crop in crops
        ]

    def _fallback_fertilizer_recommendation(self, crop_name: str) -> List[Dict]:
        """Fallback fertilizer recommendation"""
        fertilizers = self.get_fertilizer_by_crop(crop_name)
        return [
            {
                "fert_name": fert.fert_name,
                "nitrogen_ratio": fert.nitrogen_ratio,
                "phosphorus_ratio": fert.phosphorus_ratio,
                "potassium_ratio": fert.potassium_ratio,
                "description": fert.description,
                "application_method": fert.application_method,
                "recommendation_status": "Recommended"
            }
            for fert in fertilizers
        ]

    def _fallback_yield_calculation(self, ph: float, temp: float, humidity: float, rainfall: float, soil_type: str) -> float:
        """Fallback yield calculation"""
        score = 0.0
        
        # pH scoring (optimal range 6.0-7.0)
        if 6.0 <= ph <= 7.0:
            score += 1.0
        elif 5.5 <= ph < 6.0 or 7.0 < ph <= 7.5:
            score += 0.8
        elif 5.0 <= ph < 5.5 or 7.5 < ph <= 8.0:
            score += 0.6
        else:
            score += 0.4
        
        # Temperature scoring (optimal range 20-30°C)
        if 20 <= temp <= 30:
            score += 1.0
        elif 15 <= temp < 20 or 30 < temp <= 35:
            score += 0.8
        elif 10 <= temp < 15 or 35 < temp <= 40:
            score += 0.6
        else:
            score += 0.4
        
        # Humidity scoring (optimal range 60-80%)
        if 60 <= humidity <= 80:
            score += 1.0
        elif 50 <= humidity < 60 or 80 < humidity <= 90:
            score += 0.8
        elif 40 <= humidity < 50 or 90 < humidity <= 100:
            score += 0.6
        else:
            score += 0.4
        
        # Rainfall scoring (optimal range 100-300mm/month)
        if 100 <= rainfall <= 300:
            score += 1.0
        elif 50 <= rainfall < 100 or 300 < rainfall <= 500:
            score += 0.8
        elif 25 <= rainfall < 50 or 500 < rainfall <= 750:
            score += 0.6
        else:
            score += 0.4
        
        # Soil type scoring
        soil_scores = {
            'Loamy': 1.0,
            'Clay Loam': 0.9,
            'Sandy Loam': 0.9,
            'Silty Loam': 0.8,
            'Clay': 0.8,
            'Sandy': 0.7
        }
        score += soil_scores.get(soil_type, 0.6)
        
        return round((score / 5) * 100, 1)

    def _fallback_farmer_history(self, farmer_id: int, limit: int) -> List[Dict]:
        """Fallback farmer history using regular queries"""
        history = self.db.query(
            SoilData.soil_id,
            SoilData.soil_type,
            SoilData.ph_value,
            SoilData.temperature,
            SoilData.humidity,
            SoilData.rainfall,
            SoilData.season,
            SoilData.entry_date,
            CropRecommendation.crop_name,
            CropRecommendation.fertilizer,
            CropRecommendation.irrigation_method,
            CropRecommendation.yield_prediction,
            CropRecommendation.confidence_score,
            CropRecommendation.created_at.label('recommendation_date')
        ).outerjoin(
            CropRecommendation, SoilData.soil_id == CropRecommendation.soil_id
        ).filter(
            SoilData.farmer_id == farmer_id
        ).order_by(
            SoilData.entry_date.desc()
        ).limit(limit).all()
        
        return [dict(row) for row in history]

    # Dashboard and analytics
    def get_farmer_dashboard_summary(self, farmer_id: int) -> Optional[FarmerDashboardSummary]:
        """Get farmer dashboard summary"""
        farmer = self.db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()
        if not farmer:
            return None
        
        # Get soil data count
        soil_count = self.db.query(SoilData).filter(SoilData.farmer_id == farmer_id).count()
        
        # Get recommendation count
        rec_count = self.db.query(CropRecommendation).join(
            SoilData, CropRecommendation.soil_id == SoilData.soil_id
        ).filter(SoilData.farmer_id == farmer_id).count()
        
        # Get average yield prediction
        avg_yield = self.db.query(func.avg(CropRecommendation.yield_prediction)).join(
            SoilData, CropRecommendation.soil_id == SoilData.soil_id
        ).filter(SoilData.farmer_id == farmer_id).scalar()
        
        # Get last analysis date
        last_analysis = self.db.query(func.max(SoilData.entry_date)).filter(
            SoilData.farmer_id == farmer_id
        ).scalar()
        
        return FarmerDashboardSummary(
            farmer_id=farmer.farmer_id,
            farmer_name=farmer.name,
            location=farmer.location,
            total_soil_analyses=soil_count,
            total_recommendations=rec_count,
            avg_yield_prediction=round(avg_yield, 1) if avg_yield else None,
            last_analysis_date=last_analysis
        )

    def get_analysis_history(self, farmer_id: int, limit: int = 10) -> List[FarmerAnalysisHistory]:
        """Get farmer's analysis history"""
        history_data = self._fallback_farmer_history(farmer_id, limit)
        
        return [
            FarmerAnalysisHistory(
                soil_id=row['soil_id'],
                soil_type=row['soil_type'],
                ph_value=row['ph_value'],
                temperature=row['temperature'],
                humidity=row['humidity'],
                rainfall=row['rainfall'],
                season=row['season'],
                entry_date=row['entry_date'],
                crop_name=row['crop_name'],
                fertilizer=row['fertilizer'],
                irrigation_method=row['irrigation_method'],
                yield_prediction=row['yield_prediction'],
                confidence_score=row['confidence_score'],
                recommendation_date=row['recommendation_date']
            )
            for row in history_data
        ]

    # Log operations
    def get_system_logs(self, limit: int = 100) -> List[Dict]:
        """Get system logs"""
        logs = self.db.query(LogTable).order_by(
            LogTable.log_time.desc()
        ).limit(limit).all()
        
        return [
            {
                "log_id": log.log_id,
                "action": log.action,
                "table_name": log.table_name,
                "record_id": log.record_id,
                "log_time": log.log_time,
                "details": json.loads(log.details) if log.details else None
            }
            for log in logs
        ]
