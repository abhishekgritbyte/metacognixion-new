from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime, timezone
import uuid

router = APIRouter(prefix="/investors", tags=["Investors"])

# This will be set by the main server
db = None


def set_db(database):
    global db
    db = database


class InvestorCreate(BaseModel):
    name: str = Field(..., min_length=1)
    email: EmailStr
    firm: Optional[str] = None
    website: Optional[str] = None
    investment_range: Optional[str] = None
    sectors: Optional[str] = None
    message: Optional[str] = None


class InvestorResponse(BaseModel):
    id: str
    name: str
    email: str
    firm: Optional[str] = None
    website: Optional[str] = None
    investment_range: Optional[str] = None
    sectors: Optional[str] = None
    message: Optional[str] = None
    created_at: datetime


@router.post("", response_model=InvestorResponse)
async def register_investor(investor_data: InvestorCreate):
    """Register a new investor interest (public endpoint)"""
    investor_dict = investor_data.model_dump()
    investor_dict['id'] = str(uuid.uuid4())
    investor_dict['created_at'] = datetime.now(timezone.utc).isoformat()
    investor_dict['status'] = 'registered'
    
    await db.investors.insert_one(investor_dict)
    
    # Convert back for response
    investor_dict['created_at'] = datetime.fromisoformat(investor_dict['created_at'])
    
    return InvestorResponse(**investor_dict)


@router.get("", response_model=List[InvestorResponse])
async def list_investors(
    limit: int = Query(default=50, le=100),
    skip: int = 0
):
    """List all registered investors (for admin)"""
    cursor = db.investors.find({}, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit)
    investors = await cursor.to_list(limit)
    
    result = []
    for investor in investors:
        if isinstance(investor.get('created_at'), str):
            investor['created_at'] = datetime.fromisoformat(investor['created_at'])
        result.append(InvestorResponse(**investor))
    
    return result


@router.get("/stats")
async def get_investor_stats():
    """Get investor registration statistics"""
    total = await db.investors.count_documents({})
    
    return {
        "total_registered": total
    }
