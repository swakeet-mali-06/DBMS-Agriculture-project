"""
Soil data management API routes
Handles soil data entry, retrieval, and analysis
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ..db import get_db
from ..schemas import SoilDataCreate, SoilDataResponse, AnalyzeRequest, AnalyzeResponse, RecommendationResponse
from ..services.database_operations import DatabaseOperations
from ..services.logic import analyze_conditions, get_recommendations
from ..models import Farmer

router = APIRouter(prefix="/api/soil", tags=["soil-data"])


@router.post("/add", response_model=SoilDataResponse, status_code=status.HTTP_201_CREATED)
def add_soil_data(soil_data: SoilDataCreate, db: Session = Depends(get_db)):
    """Add new soil data entry"""
    db_ops = DatabaseOperations(db)
    
    # Verify farmer exists
    farmer = db_ops.get_farmer_by_id(soil_data.farmer_id)
    if not farmer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farmer not found"
        )
    
    # Create soil data entry
    new_soil_data = db_ops.create_soil_data(soil_data)
    return new_soil_data


@router.get("/{farmer_id}", response_model=List[SoilDataResponse])
def get_soil_data_by_farmer(farmer_id: int, limit: int = 10, db: Session = Depends(get_db)):
    """Get soil data for a specific farmer"""
    db_ops = DatabaseOperations(db)
    
    # Verify farmer exists
    farmer = db_ops.get_farmer_by_id(farmer_id)
    if not farmer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farmer not found"
        )
    
    soil_data = db_ops.get_soil_data_by_farmer(farmer_id, limit)
    return soil_data


@router.get("/entry/{soil_id}", response_model=SoilDataResponse)
def get_soil_data_by_id(soil_id: int, db: Session = Depends(get_db)):
    """Get specific soil data entry by ID"""
    db_ops = DatabaseOperations(db)
    soil_data = db_ops.get_soil_data_by_id(soil_id)
    
    if not soil_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Soil data not found"
        )
    
    return soil_data


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_soil_conditions(request: AnalyzeRequest, db: Session = Depends(get_db)):
    """Analyze soil conditions (legacy compatibility)"""
    try:
        return analyze_conditions(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/recommend", response_model=RecommendationResponse)
def get_soil_recommendations(request: AnalyzeRequest, db: Session = Depends(get_db)):
    """Get soil recommendations (legacy compatibility)"""
    try:
        return get_recommendations(request)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
