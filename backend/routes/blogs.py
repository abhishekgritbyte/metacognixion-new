from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from datetime import datetime, timezone

from models import (
    BlogCreate, BlogResponse, BlogInDB, BlogUpdate, BlogStatus, BlogCategory, UserInDB
)
from routes.auth import get_current_user

router = APIRouter(prefix="/blogs", tags=["Blogs"])

# This will be set by the main server
db = None


def set_db(database):
    global db
    db = database


@router.get("/public", response_model=List[BlogResponse])
async def list_public_blogs(
    category: Optional[BlogCategory] = None,
    search: Optional[str] = None,
    limit: int = Query(default=20, le=50),
    skip: int = 0
):
    """List published blogs (public endpoint)"""
    query = {"status": BlogStatus.PUBLISHED.value}
    
    if category:
        query["category"] = category.value
    
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"excerpt": {"$regex": search, "$options": "i"}}
        ]
    
    cursor = db.blogs.find(query, {"_id": 0}).sort("published_at", -1).skip(skip).limit(limit)
    blogs = await cursor.to_list(limit)
    
    result = []
    for blog in blogs:
        if isinstance(blog.get('created_at'), str):
            blog['created_at'] = datetime.fromisoformat(blog['created_at'])
        if isinstance(blog.get('updated_at'), str):
            blog['updated_at'] = datetime.fromisoformat(blog['updated_at'])
        if blog.get('published_at') and isinstance(blog['published_at'], str):
            blog['published_at'] = datetime.fromisoformat(blog['published_at'])
        result.append(BlogResponse(**blog))
    
    return result


@router.get("/public/{blog_id}", response_model=BlogResponse)
async def get_public_blog(blog_id: str):
    """Get a published blog by ID (public endpoint)"""
    blog = await db.blogs.find_one(
        {"id": blog_id, "status": BlogStatus.PUBLISHED.value},
        {"_id": 0}
    )
    
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    if isinstance(blog.get('created_at'), str):
        blog['created_at'] = datetime.fromisoformat(blog['created_at'])
    if isinstance(blog.get('updated_at'), str):
        blog['updated_at'] = datetime.fromisoformat(blog['updated_at'])
    if blog.get('published_at') and isinstance(blog['published_at'], str):
        blog['published_at'] = datetime.fromisoformat(blog['published_at'])
    
    return BlogResponse(**blog)


@router.post("", response_model=BlogResponse)
async def create_blog(
    blog_data: BlogCreate,
    current_user: UserInDB = Depends(get_current_user)
):
    """Create a new blog post"""
    blog = BlogInDB(
        **blog_data.model_dump(),
        author_id=current_user.id,
        author_name=current_user.name
    )
    
    # Calculate read time (approx 200 words per minute)
    word_count = len(blog_data.content.split())
    read_time = max(1, round(word_count / 200))
    blog.read_time = f"{read_time} min"
    
    blog_dict = blog.model_dump()
    blog_dict['created_at'] = blog_dict['created_at'].isoformat()
    blog_dict['updated_at'] = blog_dict['updated_at'].isoformat()
    blog_dict['status'] = blog_dict['status'].value
    blog_dict['category'] = blog_dict['category'].value
    
    await db.blogs.insert_one(blog_dict)
    
    # Convert back for response
    blog_dict['created_at'] = datetime.fromisoformat(blog_dict['created_at'])
    blog_dict['updated_at'] = datetime.fromisoformat(blog_dict['updated_at'])
    blog_dict['status'] = BlogStatus(blog_dict['status'])
    blog_dict['category'] = BlogCategory(blog_dict['category'])
    
    return BlogResponse(**blog_dict)


@router.get("", response_model=List[BlogResponse])
async def list_all_blogs(
    status: Optional[BlogStatus] = None,
    category: Optional[BlogCategory] = None,
    search: Optional[str] = None,
    limit: int = Query(default=50, le=100),
    skip: int = 0,
    current_user: UserInDB = Depends(get_current_user)
):
    """List all blogs (admin)"""
    query = {}
    
    if status:
        query["status"] = status.value
    
    if category:
        query["category"] = category.value
    
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"excerpt": {"$regex": search, "$options": "i"}}
        ]
    
    cursor = db.blogs.find(query, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit)
    blogs = await cursor.to_list(limit)
    
    result = []
    for blog in blogs:
        if isinstance(blog.get('created_at'), str):
            blog['created_at'] = datetime.fromisoformat(blog['created_at'])
        if isinstance(blog.get('updated_at'), str):
            blog['updated_at'] = datetime.fromisoformat(blog['updated_at'])
        if blog.get('published_at') and isinstance(blog['published_at'], str):
            blog['published_at'] = datetime.fromisoformat(blog['published_at'])
        result.append(BlogResponse(**blog))
    
    return result


@router.get("/{blog_id}", response_model=BlogResponse)
async def get_blog(
    blog_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Get a blog by ID (admin)"""
    blog = await db.blogs.find_one({"id": blog_id}, {"_id": 0})
    
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    if isinstance(blog.get('created_at'), str):
        blog['created_at'] = datetime.fromisoformat(blog['created_at'])
    if isinstance(blog.get('updated_at'), str):
        blog['updated_at'] = datetime.fromisoformat(blog['updated_at'])
    if blog.get('published_at') and isinstance(blog['published_at'], str):
        blog['published_at'] = datetime.fromisoformat(blog['published_at'])
    
    return BlogResponse(**blog)


@router.put("/{blog_id}", response_model=BlogResponse)
async def update_blog(
    blog_id: str,
    blog_data: BlogUpdate,
    current_user: UserInDB = Depends(get_current_user)
):
    """Update a blog post"""
    blog = await db.blogs.find_one({"id": blog_id})
    
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    update_data = {k: v for k, v in blog_data.model_dump().items() if v is not None}
    update_data['updated_at'] = datetime.now(timezone.utc).isoformat()
    
    # Handle status change to published
    if blog_data.status == BlogStatus.PUBLISHED and blog.get('status') != BlogStatus.PUBLISHED.value:
        update_data['published_at'] = datetime.now(timezone.utc).isoformat()
    
    # Convert enums to strings for MongoDB
    if 'status' in update_data:
        update_data['status'] = update_data['status'].value
    if 'category' in update_data:
        update_data['category'] = update_data['category'].value
    
    # Recalculate read time if content changed
    if 'content' in update_data:
        word_count = len(update_data['content'].split())
        read_time = max(1, round(word_count / 200))
        update_data['read_time'] = f"{read_time} min"
    
    await db.blogs.update_one(
        {"id": blog_id},
        {"$set": update_data}
    )
    
    updated_blog = await db.blogs.find_one({"id": blog_id}, {"_id": 0})
    if isinstance(updated_blog.get('created_at'), str):
        updated_blog['created_at'] = datetime.fromisoformat(updated_blog['created_at'])
    if isinstance(updated_blog.get('updated_at'), str):
        updated_blog['updated_at'] = datetime.fromisoformat(updated_blog['updated_at'])
    if updated_blog.get('published_at') and isinstance(updated_blog['published_at'], str):
        updated_blog['published_at'] = datetime.fromisoformat(updated_blog['published_at'])
    
    return BlogResponse(**updated_blog)


@router.delete("/{blog_id}")
async def delete_blog(
    blog_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Delete a blog post"""
    result = await db.blogs.delete_one({"id": blog_id})
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    return {"message": "Blog deleted successfully"}


@router.post("/{blog_id}/publish", response_model=BlogResponse)
async def publish_blog(
    blog_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Publish a draft blog"""
    blog = await db.blogs.find_one({"id": blog_id})
    
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    now = datetime.now(timezone.utc).isoformat()
    await db.blogs.update_one(
        {"id": blog_id},
        {"$set": {
            "status": BlogStatus.PUBLISHED.value,
            "published_at": now,
            "updated_at": now
        }}
    )
    
    updated_blog = await db.blogs.find_one({"id": blog_id}, {"_id": 0})
    if isinstance(updated_blog.get('created_at'), str):
        updated_blog['created_at'] = datetime.fromisoformat(updated_blog['created_at'])
    if isinstance(updated_blog.get('updated_at'), str):
        updated_blog['updated_at'] = datetime.fromisoformat(updated_blog['updated_at'])
    if updated_blog.get('published_at') and isinstance(updated_blog['published_at'], str):
        updated_blog['published_at'] = datetime.fromisoformat(updated_blog['published_at'])
    
    return BlogResponse(**updated_blog)


@router.post("/{blog_id}/unpublish", response_model=BlogResponse)
async def unpublish_blog(
    blog_id: str,
    current_user: UserInDB = Depends(get_current_user)
):
    """Unpublish a blog (set to draft)"""
    blog = await db.blogs.find_one({"id": blog_id})
    
    if not blog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blog not found"
        )
    
    now = datetime.now(timezone.utc).isoformat()
    await db.blogs.update_one(
        {"id": blog_id},
        {"$set": {
            "status": BlogStatus.DRAFT.value,
            "updated_at": now
        }}
    )
    
    updated_blog = await db.blogs.find_one({"id": blog_id}, {"_id": 0})
    if isinstance(updated_blog.get('created_at'), str):
        updated_blog['created_at'] = datetime.fromisoformat(updated_blog['created_at'])
    if isinstance(updated_blog.get('updated_at'), str):
        updated_blog['updated_at'] = datetime.fromisoformat(updated_blog['updated_at'])
    if updated_blog.get('published_at') and isinstance(updated_blog['published_at'], str):
        updated_blog['published_at'] = datetime.fromisoformat(updated_blog['published_at'])
    
    return BlogResponse(**updated_blog)
