from typing import List
from ..schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    SoilAnalysis,
    RecommendationResponse,
    CropSuggestion,
    FertilizerAdvice,
    IrrigationAdvice,
    PestPreventionTip,
    YieldPrediction,
)


def _categorize_ph(ph: float) -> str:
    if ph < 5.5:
        return "acidic"
    if ph <= 7.5:
        return "neutral"
    return "alkaline"


def _categorize_temp(temp_c: float) -> str:
    if temp_c < 15:
        return "low"
    if temp_c <= 30:
        return "moderate"
    return "high"


def _categorize_humidity(hpct: float) -> str:
    if hpct < 40:
        return "low"
    if hpct <= 70:
        return "moderate"
    return "high"


def _categorize_moisture(rain_mm: float) -> str:
    if rain_mm < 50:
        return "low"
    if rain_mm <= 150:
        return "moderate"
    return "high"


def analyze_conditions(req: AnalyzeRequest) -> AnalyzeResponse:
    analysis = SoilAnalysis(
        ph_category=_categorize_ph(req.soil_ph),
        moisture_level=_categorize_moisture(req.rainfall_mm_per_month),
        temp_category=_categorize_temp(req.temperature_c),
        humidity_category=_categorize_humidity(req.humidity_percent),
    )
    return AnalyzeResponse(analysis=analysis)


def _rule_based_crops(req: AnalyzeRequest) -> List[CropSuggestion]:
    suggestions: List[CropSuggestion] = []

    soil = req.soil_type.lower()
    temp = _categorize_temp(req.temperature_c)
    humid = _categorize_humidity(req.humidity_percent)
    rain = _categorize_moisture(req.rainfall_mm_per_month)
    season = req.season.lower()
    phc = _categorize_ph(req.soil_ph)

    # Very simple, readable rules
    if soil in {"loamy", "clay loam", "silty loam"} and temp in {"moderate", "high"} and rain in {"moderate", "high"} and season == "kharif":
        suggestions.append(CropSuggestion(crop="Rice", reason="Loamy soil with good rainfall in Kharif favors paddy"))

    if soil in {"loamy", "sandy loam"} and temp == "moderate" and season in {"rabi", "kharif"} and phc != "acidic":
        suggestions.append(CropSuggestion(crop="Wheat", reason="Neutral to slightly alkaline soils with moderate temperatures suit wheat"))

    if soil in {"sandy", "sandy loam"} and temp == "high" and rain == "low" and season == "kharif":
        suggestions.append(CropSuggestion(crop="Millets", reason="Drought-tolerant crops for sandy soil and low rainfall"))

    if soil in {"loamy", "clay"} and humid == "high" and season == "kharif":
        suggestions.append(CropSuggestion(crop="Maize", reason="High humidity and warm temps favor maize"))

    if soil in {"loamy", "clay"} and rain == "high" and season == "kharif":
        suggestions.append(CropSuggestion(crop="Sugarcane", reason="High rainfall and fertile soils support sugarcane"))

    if soil in {"loamy", "sandy loam"} and season == "zaid" and temp in {"moderate", "high"}:
        suggestions.append(CropSuggestion(crop="Vegetables", reason="Short-season vegetables thrive in Zaid with warm temps"))

    if not suggestions:
        suggestions.append(CropSuggestion(crop="Pulses", reason="General recommendation for moderate conditions"))

    return suggestions


def get_recommendations(req: AnalyzeRequest) -> RecommendationResponse:
    suggestions = _rule_based_crops(req)

    # Generic fertilizer advice (can be customized by soil/crop)
    if any(s.crop == "Rice" for s in suggestions):
        fertilizer = FertilizerAdvice(npk_ratio="4:2:1", notes="Split nitrogen doses; add organic compost")
        irrigation = IrrigationAdvice(method="Puddled field / controlled flooding", notes="Maintain standing water 2-5 cm during tillering")
    elif any(s.crop == "Wheat" for s in suggestions):
        fertilizer = FertilizerAdvice(npk_ratio="3:2:1", notes="Basal NPK and top-dress nitrogen at tillering")
        irrigation = IrrigationAdvice(method="Flood/furrow", notes="Irrigate at crown root initiation and heading")
    elif any(s.crop == "Sugarcane" for s in suggestions):
        fertilizer = FertilizerAdvice(npk_ratio="3:1:2", notes="High K for stalk strength; add micronutrients if deficient")
        irrigation = IrrigationAdvice(method="Drip", notes="Mulch to reduce evaporation; maintain uniform moisture")
    elif any(s.crop == "Maize" for s in suggestions):
        fertilizer = FertilizerAdvice(npk_ratio="2:1:1", notes="Place N near roots; supplement Zn if needed")
        irrigation = IrrigationAdvice(method="Sprinkler/Drip", notes="Avoid waterlogging; irrigate during tasseling and silking")
    else:
        fertilizer = FertilizerAdvice(npk_ratio="2:1:1", notes="Incorporate compost; adjust per soil test")
        irrigation = IrrigationAdvice(method="Drip", notes="Efficient water use and reduced leaf wetness")

    pest_tips = [
        PestPreventionTip(tip="Use neem-based bio-pesticides for early pest suppression"),
        PestPreventionTip(tip="Practice crop rotation to break pest cycles"),
        PestPreventionTip(tip="Monitor fields weekly; use pheromone traps where applicable"),
    ]

    # Simple yield index heuristic
    score = 0.0
    score += 1.0 if _categorize_temp(req.temperature_c) == "moderate" else 0.5
    score += 1.0 if _categorize_humidity(req.humidity_percent) == "moderate" else 0.5
    score += 1.0 if _categorize_moisture(req.rainfall_mm_per_month) == "moderate" else 0.5
    score += 1.0 if _categorize_ph(req.soil_ph) == "neutral" else 0.5
    expected_yield_index = round((score / 4.0) * 100, 1)

    yield_prediction = YieldPrediction(
        expected_yield_index=expected_yield_index,
        tips=[
            "Apply well-decomposed organic matter before sowing",
            "Mulch to conserve soil moisture",
            "Follow integrated nutrient management based on soil test",
        ],
    )

    return RecommendationResponse(
        recommended_crops=suggestions,
        fertilizer=fertilizer,
        irrigation=irrigation,
        pest_tips=pest_tips,
        yield_prediction=yield_prediction,
    )


