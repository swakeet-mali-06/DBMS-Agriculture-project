from typing import List, Optional
from pydantic import BaseModel, Field, EmailStr
from datetime import date, datetime


# Farmer schemas
class FarmerCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr = Field(..., max_length=100)
    password: str = Field(..., min_length=6, max_length=255)
    location: Optional[str] = Field(None, max_length=100)
    contact_no: Optional[str] = Field(None, max_length=15)


class FarmerResponse(BaseModel):
    farmer_id: int
    name: str
    email: str
    location: Optional[str]
    contact_no: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


class FarmerLogin(BaseModel):
    email: EmailStr
    password: str


# Soil data schemas
class SoilDataCreate(BaseModel):
    farmer_id: int
    soil_type: str = Field(..., max_length=50)
    ph_value: float = Field(..., ge=0, le=14)
    temperature: float = Field(..., description="Temperature in Celsius")
    humidity: float = Field(..., ge=0, le=100)
    rainfall: float = Field(..., ge=0)
    season: str = Field(..., max_length=50)


class SoilDataResponse(BaseModel):
    soil_id: int
    farmer_id: int
    soil_type: str
    ph_value: float
    temperature: float
    humidity: float
    rainfall: float
    season: str
    entry_date: date
    created_at: datetime
    
    class Config:
        from_attributes = True


# Crop info schemas
class CropInfoResponse(BaseModel):
    crop_id: int
    crop_name: str
    ideal_ph_min: float
    ideal_ph_max: float
    ideal_temp_min: float
    ideal_temp_max: float
    soil_type: str
    season: str
    water_requirements: Optional[str]
    growth_period_days: Optional[int]
    
    class Config:
        from_attributes = True


# Fertilizer schemas
class FertilizerResponse(BaseModel):
    fert_id: int
    fert_name: str
    nitrogen_ratio: float
    phosphorus_ratio: float
    potassium_ratio: float
    description: Optional[str]
    application_method: Optional[str]
    
    class Config:
        from_attributes = True


# Crop recommendation schemas
class CropRecommendationCreate(BaseModel):
    soil_id: int
    crop_name: str = Field(..., max_length=100)
    fertilizer: Optional[str] = Field(None, max_length=100)
    irrigation_method: Optional[str] = Field(None, max_length=100)
    yield_prediction: Optional[float] = Field(None, ge=0, le=100)
    confidence_score: Optional[float] = Field(None, ge=0, le=1)


class CropRecommendationResponse(BaseModel):
    rec_id: int
    soil_id: int
    crop_name: str
    fertilizer: Optional[str]
    irrigation_method: Optional[str]
    yield_prediction: Optional[float]
    confidence_score: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Analysis schemas (legacy compatibility)
class SoilAnalysis(BaseModel):
    ph_category: str
    moisture_level: str
    temp_category: str
    humidity_category: str


class CropSuggestion(BaseModel):
    crop: str
    reason: str


class FertilizerAdvice(BaseModel):
    npk_ratio: str
    notes: str


class IrrigationAdvice(BaseModel):
    method: str
    notes: str


class PestPreventionTip(BaseModel):
    tip: str


class YieldPrediction(BaseModel):
    expected_yield_index: float
    tips: List[str]


class AnalyzeRequest(BaseModel):
    soil_type: str = Field(..., description="Soil type e.g., clay, loamy, sandy")
    soil_ph: float = Field(..., ge=0, le=14)
    temperature_c: float = Field(..., description="Temperature in Celsius")
    humidity_percent: float = Field(..., ge=0, le=100)
    rainfall_mm_per_month: float = Field(..., ge=0)
    season: str = Field(..., description="Season e.g., Kharif, Rabi, Zaid")
    location: Optional[str] = None


class AnalyzeResponse(BaseModel):
    analysis: SoilAnalysis


class RecommendationResponse(BaseModel):
    recommended_crops: List[CropSuggestion]
    fertilizer: FertilizerAdvice
    irrigation: IrrigationAdvice
    pest_tips: List[PestPreventionTip]
    yield_prediction: YieldPrediction


class AnalyzeAndSaveResponse(BaseModel):
    id: int
    analysis: SoilAnalysis
    recommendations: RecommendationResponse


# Farmer analysis history
class FarmerAnalysisHistory(BaseModel):
    soil_id: int
    soil_type: str
    ph_value: float
    temperature: float
    humidity: float
    rainfall: float
    season: str
    entry_date: date
    crop_name: Optional[str]
    fertilizer: Optional[str]
    irrigation_method: Optional[str]
    yield_prediction: Optional[float]
    confidence_score: Optional[float]
    recommendation_date: Optional[datetime]


# Dashboard summary
class FarmerDashboardSummary(BaseModel):
    farmer_id: int
    farmer_name: str
    location: Optional[str]
    total_soil_analyses: int
    total_recommendations: int
    avg_yield_prediction: Optional[float]
    last_analysis_date: Optional[date]


