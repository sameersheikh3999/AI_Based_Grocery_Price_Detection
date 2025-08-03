from fastapi import APIRouter, Depends, HTTPException, Query, File, UploadFile
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
import json
import os

from app.models.database import get_db, Scan, DetectedItem, User
from app.routers.auth import get_current_user
from app.schemas.scans import ScanCreate, ScanResponse, DetectedItemResponse
from app.services.image_processor import ImageProcessor
from app.services.ai_detector import AIDetector
from app.core.config import settings

router = APIRouter()

# Initialize services
image_processor = ImageProcessor()
ai_detector = AIDetector()

@router.get("/", response_model=List[ScanResponse])
def get_user_scans(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user's scan history"""
    scans = db.query(Scan).filter(
        Scan.user_id == current_user.id
    ).order_by(Scan.scan_date.desc()).offset(skip).limit(limit).all()
    
    return scans

@router.get("/{scan_id}", response_model=ScanResponse)
def get_scan_details(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get detailed information about a specific scan"""
    scan = db.query(Scan).filter(
        Scan.id == scan_id,
        Scan.user_id == current_user.id
    ).first()
    
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    return scan

@router.get("/{scan_id}/items", response_model=List[DetectedItemResponse])
def get_scan_detected_items(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get detected items for a specific scan"""
    # Verify scan belongs to user
    scan = db.query(Scan).filter(
        Scan.id == scan_id,
        Scan.user_id == current_user.id
    ).first()
    
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    detected_items = db.query(DetectedItem).filter(
        DetectedItem.scan_id == scan_id
    ).all()
    
    return detected_items

@router.post("/", response_model=ScanResponse)
async def create_scan(
    file: UploadFile = File(...),
    store_name: Optional[str] = None,
    location: Optional[str] = None,
    confidence_threshold: float = 0.5,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new scan from uploaded image"""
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
        
        # Save image to uploads directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"scan_{current_user.id}_{timestamp}_{file.filename}"
        file_path = os.path.join(settings.upload_dir, filename)
        
        with open(file_path, "wb") as f:
            f.write(image_data)
        
        # Create scan record
        scan = Scan(
            user_id=current_user.id,
            image_path=file_path,
            total_items=len(detection_results.get('items', [])),
            total_price=detection_results.get('total_price', 0.0),
            confidence_score=detection_results.get('confidence_score', 0.0),
            store_name=store_name,
            location=location
        )
        
        db.add(scan)
        db.commit()
        db.refresh(scan)
        
        # Create detected items records
        for item in detection_results.get('items', []):
            detected_item = DetectedItem(
                scan_id=scan.id,
                item_name=item.get('name', 'Unknown'),
                detected_price=0.0,  # Will be updated if price is found
                confidence_score=item.get('confidence', 0.0),
                bounding_box=json.dumps(item.get('bbox', [])),
                category=item.get('category', 'unknown'),
                brand=item.get('brand', '')
            )
            db.add(detected_item)
        
        # Create price records
        for price in detection_results.get('prices', []):
            detected_item = DetectedItem(
                scan_id=scan.id,
                item_name="Price Tag",
                detected_price=price.get('value', 0.0),
                confidence_score=price.get('confidence', 0.0),
                bounding_box=json.dumps(price.get('bbox', [])),
                ocr_text=price.get('region_text', ''),
                category="price",
                brand=""
            )
            db.add(detected_item)
        
        db.commit()
        
        return scan
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing scan: {str(e)}")

@router.delete("/{scan_id}")
def delete_scan(
    scan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a scan and its associated data"""
    scan = db.query(Scan).filter(
        Scan.id == scan_id,
        Scan.user_id == current_user.id
    ).first()
    
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    # Delete associated detected items
    db.query(DetectedItem).filter(DetectedItem.scan_id == scan_id).delete()
    
    # Delete scan
    db.delete(scan)
    db.commit()
    
    # Delete image file if it exists
    if scan.image_path and os.path.exists(scan.image_path):
        try:
            os.remove(scan.image_path)
        except Exception as e:
            # Log error but don't fail the request
            print(f"Error deleting image file: {str(e)}")
    
    return {"message": "Scan deleted successfully"}

@router.get("/stats/summary")
def get_scan_stats(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get scan statistics for the user"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Get scans in date range
    scans = db.query(Scan).filter(
        Scan.user_id == current_user.id,
        Scan.scan_date >= start_date
    ).all()
    
    if not scans:
        return {
            "total_scans": 0,
            "total_items": 0,
            "total_spent": 0.0,
            "average_confidence": 0.0,
            "most_common_categories": [],
            "scan_frequency": 0.0
        }
    
    # Calculate statistics
    total_scans = len(scans)
    total_items = sum(scan.total_items for scan in scans)
    total_spent = sum(scan.total_price for scan in scans)
    average_confidence = sum(scan.confidence_score for scan in scans) / total_scans
    
    # Get most common categories
    detected_items = db.query(DetectedItem).filter(
        DetectedItem.scan_id.in_([scan.id for scan in scans])
    ).all()
    
    category_counts = {}
    for item in detected_items:
        category = item.category
        category_counts[category] = category_counts.get(category, 0) + 1
    
    most_common_categories = sorted(
        category_counts.items(), 
        key=lambda x: x[1], 
        reverse=True
    )[:5]
    
    # Calculate scan frequency (scans per day)
    scan_frequency = total_scans / days
    
    return {
        "total_scans": total_scans,
        "total_items": total_items,
        "total_spent": total_spent,
        "average_confidence": average_confidence,
        "most_common_categories": [
            {"category": cat, "count": count}
            for cat, count in most_common_categories
        ],
        "scan_frequency": scan_frequency,
        "date_range": {
            "start": start_date.isoformat(),
            "end": datetime.utcnow().isoformat()
        }
    }

@router.get("/recent/trends")
def get_recent_trends(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get recent scanning trends"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Get daily scan counts
    daily_scans = db.query(
        db.func.date(Scan.scan_date).label('date'),
        db.func.count(Scan.id).label('count')
    ).filter(
        Scan.user_id == current_user.id,
        Scan.scan_date >= start_date
    ).group_by(db.func.date(Scan.scan_date)).all()
    
    # Get daily spending
    daily_spending = db.query(
        db.func.date(Scan.scan_date).label('date'),
        db.func.sum(Scan.total_price).label('total')
    ).filter(
        Scan.user_id == current_user.id,
        Scan.scan_date >= start_date
    ).group_by(db.func.date(Scan.scan_date)).all()
    
    return {
        "daily_scans": [
            {"date": str(scan.date), "count": scan.count}
            for scan in daily_scans
        ],
        "daily_spending": [
            {"date": str(spend.date), "total": float(spend.total)}
            for spend in daily_spending
        ]
    }

@router.put("/{scan_id}/update")
def update_scan_details(
    scan_id: int,
    store_name: Optional[str] = None,
    location: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update scan details"""
    scan = db.query(Scan).filter(
        Scan.id == scan_id,
        Scan.user_id == current_user.id
    ).first()
    
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    if store_name is not None:
        scan.store_name = store_name
    if location is not None:
        scan.location = location
    
    db.commit()
    db.refresh(scan)
    
    return scan 