"""FastAPI main application entry point"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
import logging
from dotenv import load_dotenv

load_dotenv()

from database import init_db
from ml_engine import get_model_status
from auth import validate_secret_key

validate_secret_key()
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"))

if os.getenv("AUTO_INIT_DB", "false").lower() == "true":
    init_db()

app = FastAPI(
    title="Mandlakazi GeoProspector AI",
    description="Production-grade geospatial mineral intelligence platform",
    version="1.0.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
        "http://localhost:3000",
        os.getenv("FRONTEND_URL", "http://localhost:5173")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from analysis_api import router as analysis_router
from auth import router as auth_router

app.include_router(analysis_router)
app.include_router(auth_router)

# Health check endpoint
@app.get("/health")
async def health():
    model = get_model_status()
    return {
        "status": "healthy" if model["ready"] else "degraded",
        "service": "Mandlakazi GeoProspector API",
        "version": "1.0.0",
        "database_configured": bool(os.getenv("DATABASE_URL")),
        "earth_engine_configured": bool(os.getenv("GOOGLE_CLOUD_PROJECT") or os.getenv("EARTHENGINE_PROJECT")),
        "report_bucket_configured": bool(os.getenv("REPORT_BUCKET")),
        "model": model,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
