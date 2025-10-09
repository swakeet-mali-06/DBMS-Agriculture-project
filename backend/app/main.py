from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .routers import analysis, farmers, soil_data, crops, admin
from .db import Base, engine, create_tables
import os


def create_app() -> FastAPI:
    app = FastAPI(
        title="Smart Agriculture API", 
        version="2.0.0",
        description="Enhanced Smart Agriculture API with comprehensive database management",
        docs_url="/docs",
        redoc_url="/redoc"
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Create database tables
    create_tables()

    # Include all routers
    app.include_router(analysis.router, prefix="", tags=["legacy-analysis"])
    app.include_router(farmers.router, tags=["farmers"])
    app.include_router(soil_data.router, tags=["soil-data"])
    app.include_router(crops.router, tags=["crops"])
    app.include_router(admin.router, tags=["admin-db"])

    @app.get("/health")
    def health() -> dict:
        return {
            "status": "ok",
            "version": "2.0.0",
            "database": os.getenv("DATABASE_TYPE", "sqlite")
        }

    @app.get("/")
    def root() -> dict:
        return {
            "message": "Smart Agriculture API v2.0",
            "docs": "/docs",
            "health": "/health",
            "features": [
                "Farmer Management",
                "Soil Data Analysis", 
                "Crop Recommendations",
                "Fertilizer Guidance",
                "Yield Prediction",
                "Database Analytics"
            ]
        }

    return app


app = create_app()


