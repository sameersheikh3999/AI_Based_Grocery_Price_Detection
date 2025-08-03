from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.models.database import get_db, GroceryItem, PriceHistory
from app.routers.auth import get_current_user
from app.schemas.items import GroceryItemCreate, GroceryItemResponse, PriceHistoryCreate, PriceHistoryResponse

router = APIRouter()

@router.get("/", response_model=List[GroceryItemResponse])
def get_grocery_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    category: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get list of grocery items with optional filtering"""
    query = db.query(GroceryItem)
    
    if category:
        query = query.filter(GroceryItem.category == category)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (GroceryItem.name.ilike(search_term)) |
            (GroceryItem.brand.ilike(search_term)) |
            (GroceryItem.description.ilike(search_term))
        )
    
    items = query.offset(skip).limit(limit).all()
    return items

@router.get("/categories")
def get_categories(db: Session = Depends(get_db)):
    """Get all available grocery categories"""
    categories = db.query(GroceryItem.category).distinct().all()
    return [category[0] for category in categories if category[0]]

@router.get("/{item_id}", response_model=GroceryItemResponse)
def get_grocery_item(item_id: int, db: Session = Depends(get_db)):
    """Get a specific grocery item by ID"""
    item = db.query(GroceryItem).filter(GroceryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Grocery item not found")
    return item

@router.post("/", response_model=GroceryItemResponse)
def create_grocery_item(
    item: GroceryItemCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Create a new grocery item"""
    # Check if item already exists
    existing_item = db.query(GroceryItem).filter(
        (GroceryItem.name == item.name) &
        (GroceryItem.brand == item.brand)
    ).first()
    
    if existing_item:
        raise HTTPException(status_code=400, detail="Item already exists")
    
    db_item = GroceryItem(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    return db_item

@router.put("/{item_id}", response_model=GroceryItemResponse)
def update_grocery_item(
    item_id: int,
    item_update: GroceryItemCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Update a grocery item"""
    db_item = db.query(GroceryItem).filter(GroceryItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Grocery item not found")
    
    # Update item fields
    for field, value in item_update.dict().items():
        setattr(db_item, field, value)
    
    db_item.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_item)
    
    return db_item

@router.delete("/{item_id}")
def delete_grocery_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete a grocery item"""
    db_item = db.query(GroceryItem).filter(GroceryItem.id == item_id).first()
    if not db_item:
        raise HTTPException(status_code=404, detail="Grocery item not found")
    
    db.delete(db_item)
    db.commit()
    
    return {"message": "Grocery item deleted successfully"}

@router.get("/{item_id}/price-history", response_model=List[PriceHistoryResponse])
def get_item_price_history(
    item_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get price history for a specific item"""
    # Check if item exists
    item = db.query(GroceryItem).filter(GroceryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Grocery item not found")
    
    price_history = db.query(PriceHistory).filter(
        PriceHistory.item_id == item_id
    ).order_by(PriceHistory.date_recorded.desc()).offset(skip).limit(limit).all()
    
    return price_history

@router.post("/{item_id}/price", response_model=PriceHistoryResponse)
def add_price_history(
    item_id: int,
    price_data: PriceHistoryCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Add price history for a specific item"""
    # Check if item exists
    item = db.query(GroceryItem).filter(GroceryItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Grocery item not found")
    
    # Create price history entry
    db_price = PriceHistory(
        item_id=item_id,
        **price_data.dict()
    )
    
    db.add(db_price)
    db.commit()
    db.refresh(db_price)
    
    # Update average price for the item
    avg_price = db.query(PriceHistory.price).filter(
        PriceHistory.item_id == item_id
    ).all()
    
    if avg_price:
        item.average_price = sum(p[0] for p in avg_price) / len(avg_price)
        db.commit()
    
    return db_price

@router.get("/search/suggestions")
def get_search_suggestions(
    query: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """Get search suggestions for grocery items"""
    search_term = f"%{query}%"
    
    suggestions = db.query(GroceryItem.name, GroceryItem.brand, GroceryItem.category).filter(
        (GroceryItem.name.ilike(search_term)) |
        (GroceryItem.brand.ilike(search_term))
    ).distinct().limit(limit).all()
    
    return [
        {
            "name": suggestion[0],
            "brand": suggestion[1],
            "category": suggestion[2]
        }
        for suggestion in suggestions
    ]

@router.get("/stats/overview")
def get_items_overview(db: Session = Depends(get_db)):
    """Get overview statistics for grocery items"""
    total_items = db.query(GroceryItem).count()
    categories_count = db.query(GroceryItem.category).distinct().count()
    
    # Get average price by category
    avg_prices = db.query(
        GroceryItem.category,
        db.func.avg(GroceryItem.average_price).label('avg_price')
    ).filter(GroceryItem.average_price.isnot(None)).group_by(GroceryItem.category).all()
    
    return {
        "total_items": total_items,
        "categories_count": categories_count,
        "average_prices_by_category": [
            {"category": item[0], "average_price": float(item[1])}
            for item in avg_prices
        ]
    } 