from typing import List, Optional
from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    soil_type: str = Field(..., description="Soil type e.g., clay, loamy, sandy")
    soil_ph: float = Field(..., ge=0, le=14)
    temperature_c: float = Field(..., description="Temperature in Celsius")
    humidity_percent: float = Field(..., ge=0, le=100)
    rainfall_mm_per_month: float = Field(..., ge=0)
    season: str = Field(..., description="Season e.g., Kharif, Rabi, Zaid")
    location: Optional[str] = None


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


