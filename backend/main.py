from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import uvicorn
import os
from datetime import datetime
import logging

from app.models.database import engine, Base
from app.routers import items, auth, scans
from app.core.config import settings
from app.services.image_processor import ImageProcessor
from app.services.ai_detector import AIDetector

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Grocery Price Detection AI",
    description="AI-powered application for detecting grocery items and prices from images",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(items.router, prefix="/api/items", tags=["Items"])
app.include_router(scans.router, prefix="/api/scans", tags=["Scans"])

# Initialize services
image_processor = ImageProcessor()
ai_detector = AIDetector()

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to Grocery Price Detection AI API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/detect")
async def detect_grocery_items(
    file: UploadFile = File(...),
    confidence_threshold: float = 0.5
):
    """
    Detect grocery items and prices from uploaded image
    """
    try:
        # Validate file type
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Process image
        image_data = await file.read()
        processed_image = image_processor.process_image(image_data)
        
        # Detect items and prices
        detection_results = ai_detector.detect_items_and_prices(
            processed_image, 
            confidence_threshold
        )
        
        return {
            "success": True,
            "results": detection_results,
            "image_name": file.filename,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@app.post("/api/analyze-batch")
async def analyze_batch_images(
    files: List[UploadFile] = File(...),
    confidence_threshold: float = 0.5
):
    """
    Analyze multiple images in batch
    """
    try:
        results = []
        
        for file in files:
            if not file.content_type.startswith("image/"):
                continue
                
            image_data = await file.read()
            processed_image = image_processor.process_image(image_data)
            
            detection_results = ai_detector.detect_items_and_prices(
                processed_image, 
                confidence_threshold
            )
            
            results.append({
                "filename": file.filename,
                "results": detection_results
            })
        
        return {
            "success": True,
            "batch_results": results,
            "total_images": len(results),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error processing batch images: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing batch: {str(e)}")

@app.get("/api/models/status")
async def get_model_status():
    """
    Get status of AI models
    """
    try:
        model_status = ai_detector.get_model_status()
        return {
            "success": True,
            "models": model_status,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting model status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting model status: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 