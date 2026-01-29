from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from datetime import datetime, timezone

from models import (
    LeadCreate, LeadResponse, LeadInDB, LeadUpdate, LeadStatus, UserInDB
)
from routes.auth import get_current_user

router = APIRouter(prefix="/leads", tags=["Leads"])

# This will be set by the main server
db = None


def set_db(database):
    global db
    db = database


@router.post("", response_model=LeadResponse)
async def create_lead(lead_data: LeadCreate):
    """Create a new lead (public endpoint for contact form)"""
    lead = LeadInDB(**lead_data.model_dump())
    
    lead_dict = lead.model_dump()
    lead_dict['created_at'] = lead_dict['created_at'].isoformat()
    lead_dict['updated_at'] = lead_dict['updated_at'].isoformat()
    
    await db.leads.insert_one(lead_dict)
    
    # Convert back for response
    lead_dict['created_at'] = datetime.fromisoformat(lead_dict['created_at'])
    lead_dict['updated_at'] = datetime.fromisoformat(lead_dict['updated_at'])
    
    return LeadResponse(**lead_dict)


@router.get("", response_model=List[LeadResponse])
async def list_leads(
    status: Optional[LeadStatus] = None,
    search: Optional[str] = None,
    limit: int = Query(default=50, le=100),
    skip: int = 0,
    current_user: UserInDB = Depends(get_current_user)
):
    """List all leads with optional filtering"""
    query = {}
    
    if status:
        query["status"] = status.value
    
    if search:
        query["$or"] = [
            {"name": {"$regex": search, "$options": "i"}},
            {"email": {"$regex": search, "$options": "i"}},
            {"company": {"$regex": search, "$options": "i"}}
        ]
    
    cursor = db.leads.find(query, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit)
    leads = await cursor.to_list(limit)
    
    result = []
    for lead in leads:
        if isinstance(lead.get('created_at'), str):
            lead['created_at'] = datetime.fromisoformat(lead['created_at'])
        if isinstance(lead.get('updated_at'), str):
            lead['updated_at'] = datetime.fromisoformat(lead['updated_at'])
        result.append(LeadResponse(**lead))
    
    return result


@router.get("/stats")
async def get_lead_stats(current_user: UserInDB = Depends(get_current_user)):
    """Get lead statistics for dashboard"""
    total = await db.leads.count_documents({})
    new = await db.leads.count_documents({"status": LeadStatus.NEW.value})
    contacted = await db.leads.count_documents({"status": LeadStatus.CONTACTED.value})
    qualified = await db.leads.count_documents({"status": LeadStatus.QUALIFIED.value})
    converted = await db.leads.count_documents({"status": LeadStatus.CONVERTED.value})
    not_a_fit = await db.leads.count_documents({"status": LeadStatus.NOT_A_FIT.value})
    
    # Calculate conversion rate
    conversion_rate = 0
    if total > 0:
        conversion_rate = round((converted / total) * 100, 1)
    
    return {
        "total": total,
        "new": new,
        "contacted": contacted,
        "qualified": qualified,
        "converted": converted,
        "not_a_fit": not_a_fit,
        "conversion_rate": conversion_rate
    }


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get a specific lead"""
    lead = await db.leads.find_one({"id": lead_id}, {"_id": 0})
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    if isinstance(lead.get('created_at'), str):
        lead['created_at'] = datetime.fromisoformat(lead['created_at'])
    if isinstance(lead.get('updated_at'), str):
        lead['updated_at'] = datetime.fromisoformat(lead['updated_at'])
    
    return LeadResponse(**lead)


@router.put("/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: str,
    lead_data: LeadUpdate,
    current_user: UserInDB = Depends(get_current_user)
):
    """Update a lead's status, notes, or assignment"""
    lead = await db.leads.find_one({"id": lead_id})
    
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    update_data = {k: v for k, v in lead_data.model_dump().items() if v is not None}
    update_data['updated_at'] = datetime.now(timezone.utc).isoformat()
    
    # Convert enum to string for MongoDB
    if 'status' in update_data:
        update_data['status'] = update_data['status'].value
    
    await db.leads.update_one(
        {"id": lead_id},
        {"$set": update_data}
    )
    
    updated_lead = await db.leads.find_one({"id": lead_id}, {"_id": 0})
    if isinstance(updated_lead.get('created_at'), str):
        updated_lead['created_at'] = datetime.fromisoformat(updated_lead['created_at'])
    if isinstance(updated_lead.get('updated_at'), str):
        updated_lead['updated_at'] = datetime.fromisoformat(updated_lead['updated_at'])
    
    return LeadResponse(**updated_lead)


@router.delete("/{lead_id}")
async def delete_lead(
    lead_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Delete a lead"""
    result = await db.leads.delete_one({"id": lead_id})
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )
    
    return {"message": "Lead deleted successfully"}
