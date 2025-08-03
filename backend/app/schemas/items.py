from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class GroceryItemBase(BaseModel):
    name: str
    category: str
    brand: Optional[str] = None
    description: Optional[str] = None
    average_price: Optional[float] = None
    unit: Optional[str] = None

class GroceryItemCreate(GroceryItemBase):
    pass

class GroceryItemResponse(GroceryItemBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class PriceHistoryBase(BaseModel):
    price: float
    store_name: Optional[str] = None
    location: Optional[str] = None
    source: str = "manual"

class PriceHistoryCreate(PriceHistoryBase):
    pass

class PriceHistoryResponse(PriceHistoryBase):
    id: int
    item_id: int
    date_recorded: datetime
    
    class Config:
        from_attributes = True

class ItemSearchResult(BaseModel):
    name: str
    brand: Optional[str]
    category: Optional[str]
    average_price: Optional[float]
    confidence: float 