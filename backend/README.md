# Smart Agriculture API (FastAPI)

## Quickstart

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
python -m app  # runs uvicorn with reload on port 8000
```

## Endpoints
- GET /health – service status
- POST /analyze – input soil/env params, returns analysis
- POST /recommendations – returns crops, fertilizer, irrigation, pest tips, yield index

## Request Schema
```json
{
  "soil_type": "Loamy",
  "soil_ph": 6.8,
  "temperature_c": 28,
  "humidity_percent": 65,
  "rainfall_mm_per_month": 200,
  "season": "Kharif",
  "location": "Pune"
}
```

## Notes
- SQLite database at `backend/app/smart_agri.db` will be created automatically when models are first used.
- Add weather integration later by calling OpenWeather and enriching AnalyzeRequest.

