"""Main FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from app.api import stores, actions
from app.utils.logging import setup_logging

# Load environment variables
load_dotenv()

# Setup logging
setup_logging(os.getenv("LOG_LEVEL", "INFO"))

# Create FastAPI app
app = FastAPI(
    title="Netatron Bot API",
    description="WooCommerce AI Agent Backend - ETAP 1",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(stores.router)
app.include_router(actions.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Netatron Bot API - ETAP 1",
        "version": "1.0.0",
        "endpoints": {
            "discover_store": "POST /stores/discover",
            "get_capabilities": "GET /stores/{store_id}/capabilities",
            "execute_action": "POST /actions/execute"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}
