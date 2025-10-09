from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from ..schemas import AnalyzeRequest, AnalyzeResponse, RecommendationResponse, AnalyzeAndSaveResponse
from ..services.logic import analyze_conditions, get_recommendations
from ..db import get_db
from sqlalchemy.orm import Session
from ..models import FarmerEntry


router = APIRouter()


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: AnalyzeRequest, db: Session = Depends(get_db)) -> AnalyzeResponse:
    try:
        # Only compute and return analysis; do not persist to avoid duplicates
        return analyze_conditions(req)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/recommendations", response_model=RecommendationResponse)
def recommendations(req: AnalyzeRequest, db: Session = Depends(get_db)) -> RecommendationResponse:
    try:
        # Compute and return only, persistence is handled by /analyze-and-save
        return get_recommendations(req)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/analyze-and-save", response_model=AnalyzeAndSaveResponse)
def analyze_and_save(req: AnalyzeRequest, db: Session = Depends(get_db)) -> AnalyzeAndSaveResponse:
    try:
        analysis = analyze_conditions(req)
        recs = get_recommendations(req)
        entry = FarmerEntry(
            soil_type=req.soil_type,
            soil_ph=req.soil_ph,
            temperature_c=req.temperature_c,
            humidity_percent=req.humidity_percent,
            rainfall_mm_per_month=req.rainfall_mm_per_month,
            season=req.season,
            location=req.location,
            analysis=analysis.model_dump(),
            recommendations=recs.model_dump(),
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
        return AnalyzeAndSaveResponse(id=entry.id, analysis=analysis.analysis, recommendations=recs)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/history")
def history(db: Session = Depends(get_db)):
    entries = (
        db.query(FarmerEntry)
        .order_by(FarmerEntry.created_at.desc())
        .limit(50)
        .all()
    )
    # Return as simple JSON list
    return [
        {
            "id": e.id,
            "soil_type": e.soil_type,
            "soil_ph": e.soil_ph,
            "temperature_c": e.temperature_c,
            "humidity_percent": e.humidity_percent,
            "rainfall_mm_per_month": e.rainfall_mm_per_month,
            "season": e.season,
            "location": e.location,
            "analysis": e.analysis,
            "recommendations": e.recommendations,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in entries
    ]


