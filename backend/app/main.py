from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .routers import analysis
from .db import Base, engine


def create_app() -> FastAPI:
    app = FastAPI(title="Smart Agriculture API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    app.include_router(analysis.router, prefix="")

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()


