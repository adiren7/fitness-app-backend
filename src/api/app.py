"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import router

app = FastAPI(
    title="Fitness Tracking Agents API",
    description="""
    AI-powered fitness tracking system with multi-agent architecture.
    
    This API accepts text or audio input about:
    - Meals and nutrition
    - Lifestyle activities (sleep, mood, stress, hydration)
    - Training and exercise sessions
    
    The agent team processes input, logs data, and generates daily reports
    stored in user-specific folders.
    """,
    version="0.1.0",
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routes
app.include_router(router, prefix="/api/v1", tags=["fitness"])


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "service": "Fitness Tracking Agents API",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
