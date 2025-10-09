# Smart Agriculture Advisor: Database-Centric Crop Recommendation

## Problem Statement
- Fragmented advisory systems provide generic recommendations.
- Farmers need data-driven, location- & condition-aware crop suggestions.
- Goal: build a DB-backed system that analyzes soil & weather and recommends crops with clear rationale, fertilizer, irrigation, and expected yield index.

## Data Sources (Used)
- crop_yield.csv → Ingested into `cropdataset` for analytics (≈19,689 rows).
- App inputs → Soil pH, temperature, humidity, rainfall, season, soil type.
- Curated agronomy ranges (DB) → `cropinfo` (ideal pH & temperature ranges by crop/season/soil).

## Database (3NF) – Core Tables
- `farmer(farmer_id, name, email, location, ...)`
- `soildata(soil_id, farmer_id, soil_type, ph_value, temperature, humidity, rainfall, season, ...)`
- `cropinfo(crop_id, crop_name, ideal_ph_min, ideal_ph_max, ideal_temp_min, ideal_temp_max, soil_type, season, ...)`
- `fertilizer(fert_id, fert_name, nitrogen_ratio, phosphorus_ratio, potassium_ratio, ...)`
- `croprecommendation(rec_id, soil_id, crop_name, fertilizer, irrigation_method, yield_prediction, confidence_score, ...)`
- Analytics & reference:
  - `cropdataset(id, crop_name, crop_year, season, state, area, production, annual_rainfall, fertilizer, pesticide, yield_value)`
  - `cropvariety(variety_id, crop_name, variety_name, maturity_days, yield_range, season, region, notes)`

## System Pipeline
1) Input capture (UI): soil_type, soil_ph, temperature, humidity, rainfall, season.
2) Persist input in `soildata`.
3) Recommend (DB-first):
   - Query `cropinfo` by (season + soil_type) → else (season) → else all.
   - Score each candidate by closeness to pH and temperature:
     - pH penalty = distance outside [ideal_ph_min, ideal_ph_max] (0 if inside).
     - Temp penalty = distance outside [ideal_temp_min, ideal_temp_max] (0 if inside).
     - Total penalty = pH penalty + temp penalty. Lower is better.
   - Rank and select Top-K.
4) Enrich recommendation:
   - Fertilizer NPK ratio & irrigation defaults based on top crop.
   - Yield index heuristic based on pH, temp, humidity, rainfall categories (0–100%).
5) Persist top 3 to `croprecommendation` and display full report.

## Prediction (Database-Driven) – Scoring Details
- Inputs: pH (p), Temp (t)
- For each candidate crop c with ranges:
  - `ph_penalty = max(0, ideal_ph_min - p, p - ideal_ph_max)`
  - `temp_penalty = max(0, ideal_temp_min - t, t - ideal_temp_max)`
  - `penalty_c = ph_penalty + temp_penalty`
- Rank by ascending `penalty_c`. Ties broken by tighter ranges.
- Output: 3–5 crops with explanations and management guidance.

## Yield Index (0–100)
- Score components (equal weights):
  - Temperature category (optimal/moderate)
  - Humidity category (optimal/moderate)
  - Rainfall category (optimal/moderate)
  - pH category (neutral)
- Convert average score → percentage (rounded to 0.1%).

## Fairness & Correctness Strategy
- Rules removed from primary path; DB (`cropinfo`) is the source of truth.
- Model is deterministic, transparent, and auditable (no black-box ML).
- All thresholds & ranges are visible in DB and adjustable by domain experts.
- Clear, human-readable rationale accompanies every recommendation.

## Implementation Highlights
- Backend: FastAPI + SQLAlchemy + Pydantic.
- Frontend: React + TypeScript + Tailwind + Recharts.
- Admin APIs: view schema, browse data, export CSV/JSON.
- Database Explorer UI: table counts, schema, data preview, pagination.

## Example Recommendation (Report Sections)
1) Summary
   - Recommended Crops: Rice, Wheat, Maize
   - Yield Index: 83.5%
   - Mode: DB (cropinfo)
2) Soil & Climate Analysis
   - pH: 6.6 (Neutral)
   - Temp: 28°C (Moderate)
   - Humidity: 65% (Moderate)
   - Rainfall: 200 mm/month (High–Moderate)
3) Crop Rationale
   - Rice: Best match; ideal pH 5.5–7.0, temp 20–35°C, Kharif/Loamy
   - Wheat: Near match; pH 6.0–7.5, temp 15–25°C, Rabi/Loamy
   - Maize: Near match; pH 5.8–7.2, temp 18–30°C, Kharif/Loamy
4) Fertilizer & Irrigation
   - NPK: 4:2:1 (rice), Split N; compost recommended
   - Irrigation: Flood/controlled; maintain shallow water when indicated
5) Pest & Management Tips
   - Neem-based bio-pesticides, crop rotation, resistant varieties
6) Data Lineage
   - Derived from `cropinfo` (pH/temp ranges), input `soildata` record #

## Evaluation (How to Demonstrate)
- Case studies with known agronomic conditions (pH, temp, rainfall) across Kharif/Rabi/Zaid.
- Compare DB-driven results vs. extension advisories.
- Sensitivity analysis: vary pH ±0.5, temp ±3°C.
- Sanity checks: crops not in season or grossly out-of-range are ranked low.

## Screens for Poster
- Home & Hero (mission, value).
- Analysis Form (inputs).
- Results Dashboard (Top crops, Yield index radial chart, tips).
- Database Explorer (schema & data for `cropinfo`, `soildata`, `croprecommendation`).

## Key API Endpoints (Demo)
- POST /api/crops/analyze-and-recommend?farmer_id=1
- GET  /api/admin/db/schema
- GET  /api/admin/db/data?table=cropinfo&page=1&page_size=50
- GET  /api/admin/db/export?table=croprecommendation&format=csv

## How to Ensure Quality
- Populate `cropinfo` with authoritative agronomic ranges (state-wise/season-wise/soil-type-wise) from ICAR/SAU manuals.
- Use Database Explorer to audit ranges and adjust per geography.
- Log recommendations in `croprecommendation` for traceability and review.

## Future Work
- Regionalization: link to weather normals and soil maps per district.
- Confidence scoring: add frequency priors from `cropdataset`.
- Farmer feedback loop and outcomes tracking.
- Multi-lingual UI and offline-first mobile app.

## Credits
- Tech: FastAPI, SQLAlchemy, React, Tailwind, Recharts.
- Data: User-provided datasets + curated agronomy ranges (to be expanded).
