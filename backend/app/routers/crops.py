"""
Crop and recommendation management API routes
Handles crop information, recommendations, and fertilizer data
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from ..db import get_db
from ..schemas import (
    CropInfoResponse, FertilizerResponse, CropRecommendationCreate,
    CropRecommendationResponse, AnalyzeRequest, RecommendationResponse
)
from ..services.database_operations import DatabaseOperations
from ..services.logic import get_recommendations, recommend_from_db

router = APIRouter(prefix="/api/crops", tags=["crops"])


@router.get("/all", response_model=List[CropInfoResponse])
def get_all_crops(db: Session = Depends(get_db)):
    db_ops = DatabaseOperations(db)
    crops = db_ops.get_all_crops()
    return crops


@router.get("/recommendations", response_model=List[CropRecommendationResponse])
def get_all_recommendations(limit: int = 50, db: Session = Depends(get_db)):
    db_ops = DatabaseOperations(db)
    recommendations = db_ops.get_all_recommendations(limit)
    return recommendations


@router.get("/recommendations/{soil_id}", response_model=List[CropRecommendationResponse])
def get_recommendations_by_soil_id(soil_id: int, db: Session = Depends(get_db)):
    db_ops = DatabaseOperations(db)
    recommendations = db_ops.get_recommendations_by_soil_id(soil_id)
    return recommendations


@router.post("/recommend", response_model=CropRecommendationResponse, status_code=status.HTTP_201_CREATED)
def create_crop_recommendation(
    recommendation: CropRecommendationCreate, 
    db: Session = Depends(get_db)
):
    db_ops = DatabaseOperations(db)
    
    soil_data = db_ops.get_soil_data_by_id(recommendation.soil_id)
    if not soil_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Soil data not found"
        )
    
    new_recommendation = db_ops.create_crop_recommendation(recommendation)
    return new_recommendation


@router.post("/analyze-and-recommend")
def analyze_and_recommend_crops(
    request: AnalyzeRequest, 
    farmer_id: int,
    db: Session = Depends(get_db)
):
    db_ops = DatabaseOperations(db)
    
    try:
        # Create soil data entry from request
        from ..schemas import SoilDataCreate
        soil_create = SoilDataCreate(
            farmer_id=farmer_id,
            soil_type=request.soil_type,
            ph_value=request.soil_ph,
            temperature=request.temperature_c,
            humidity=request.humidity_percent,
            rainfall=request.rainfall_mm_per_month,
            season=request.season
        )
        soil_response = db_ops.create_soil_data(soil_create)
        
        # DB-backed recommendations first
        db_recs = recommend_from_db(request, db)
        legacy_recs = None
        if not db_recs:
            legacy_recs = get_recommendations(request)

        final_recs = db_recs or legacy_recs
        if not final_recs:
            raise HTTPException(status_code=500, detail="No recommendations available")

        # Persist top 3 as CropRecommendation rows
        created_recommendations = []
        for s in final_recs.recommended_crops[:3]:
            rec_create = CropRecommendationCreate(
                soil_id=soil_response.soil_id,
                crop_name=s.crop,
                fertilizer=final_recs.fertilizer.npk_ratio,
                irrigation_method=final_recs.irrigation.method,
                yield_prediction=final_recs.yield_prediction.expected_yield_index,
                confidence_score=0.8
            )
            created_rec = db_ops.create_crop_recommendation(rec_create)
            created_recommendations.append(created_rec)

        return {
            "soil_analysis_id": soil_response.soil_id,
            "recommendation_mode": "db" if db_recs else "legacy",
            "recommendation_preview": final_recs,
            "created_recommendations": created_recommendations
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing recommendation: {str(e)}"
        )


@router.get("/fertilizers", response_model=List[FertilizerResponse])
def get_all_fertilizers(db: Session = Depends(get_db)):
    db_ops = DatabaseOperations(db)
    fertilizers = db_ops.get_all_fertilizers()
    return fertilizers


@router.get("/fertilizers/crop/{crop_name}", response_model=List[FertilizerResponse])
def get_fertilizers_by_crop(crop_name: str, db: Session = Depends(get_db)):
    db_ops = DatabaseOperations(db)
    fertilizers = db_ops.get_fertilizer_by_crop(crop_name)
    return fertilizers


@router.post("/recommend-legacy", response_model=RecommendationResponse)
def get_legacy_recommendations(request: AnalyzeRequest, db: Session = Depends(get_db)):
    try:
        return get_recommendations(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
