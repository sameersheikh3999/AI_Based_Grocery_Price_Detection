from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class DetectedItemBase(BaseModel):
    item_name: str
    detected_price: float
    confidence_score: float
    bounding_box: str
    ocr_text: Optional[str] = None
    category: str
    brand: Optional[str] = None

class DetectedItemResponse(DetectedItemBase):
    id: int
    scan_id: int
    
    class Config:
        from_attributes = True

class ScanBase(BaseModel):
    image_path: str
    total_items: int
    total_price: float
    confidence_score: float
    store_name: Optional[str] = None
    location: Optional[str] = None

class ScanCreate(ScanBase):
    pass

class ScanResponse(ScanBase):
    id: int
    user_id: int
    scan_date: datetime
    
    class Config:
        from_attributes = True

class ScanWithItems(ScanResponse):
    detected_items: List[DetectedItemResponse] = [] 