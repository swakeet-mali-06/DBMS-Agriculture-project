from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from ..schemas import AnalyzeRequest, AnalyzeResponse, RecommendationResponse, AnalyzeAndSaveResponse
from ..services.logic import analyze_conditions, get_recommendations
from ..db import get_db
from sqlalchemy.orm import Session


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
        # Compute and return only, persistence is handled by /api routes
        return get_recommendations(req)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/analyze-and-save", response_model=AnalyzeAndSaveResponse)
def analyze_and_save(req: AnalyzeRequest, db: Session = Depends(get_db)) -> AnalyzeAndSaveResponse:
    try:
        # Legacy compatibility: compute analysis & recommendations without persistence
        analysis = analyze_conditions(req)
        recs = get_recommendations(req)
        return AnalyzeAndSaveResponse(id=0, analysis=analysis.analysis, recommendations=recs)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/history")
def history(db: Session = Depends(get_db)):
    # Legacy compatibility: no persisted entries via this router in v2
    return []


