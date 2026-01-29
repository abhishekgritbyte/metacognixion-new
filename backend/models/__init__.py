from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List
from datetime import datetime, timezone
from enum import Enum
import uuid


class UserRole(str, Enum):
    ADMIN = "admin"
    MEMBER = "member"


class LeadStatus(str, Enum):
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    CONVERTED = "converted"
    NOT_A_FIT = "not_a_fit"


class LeadStage(str, Enum):
    IDEA = "idea"
    PRE_SEED = "pre_seed"
    SEED = "seed"
    SERIES_A = "series_a"
    GROWTH = "growth"


# User Models
class UserBase(BaseModel):
    email: EmailStr
    name: str
    role: UserRole = UserRole.MEMBER


class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str
    role: UserRole = UserRole.MEMBER


class UserInvite(BaseModel):
    email: EmailStr
    name: str
    role: UserRole = UserRole.MEMBER


class UserUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[UserRole] = None


class PasswordChange(BaseModel):
    current_password: str
    new_password: str


class UserInDB(UserBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    hashed_password: str
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    invited_by: Optional[str] = None


class UserResponse(UserBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str
    is_active: bool
    created_at: datetime


# Auth Models
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# Lead Models
class LeadBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    company: Optional[str] = None
    stage: Optional[LeadStage] = None
    budget: Optional[str] = None
    timeline: Optional[str] = None
    message: Optional[str] = None
    how_can_help: Optional[str] = None


class LeadCreate(LeadBase):
    pass


class LeadUpdate(BaseModel):
    status: Optional[LeadStatus] = None
    notes: Optional[str] = None
    assigned_to: Optional[str] = None


class LeadInDB(LeadBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: LeadStatus = LeadStatus.NEW
    notes: Optional[str] = None
    assigned_to: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class LeadResponse(LeadBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str
    status: LeadStatus
    notes: Optional[str] = None
    assigned_to: Optional[str] = None
    created_at: datetime
    updated_at: datetime


# Blog Models
class BlogStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"


class BlogCategory(str, Enum):
    VALIDATION = "validation"
    PRODUCT = "product"
    FOUNDER = "founder"
    SCALING = "scaling"


class BlogBase(BaseModel):
    title: str
    excerpt: str
    content: str
    category: BlogCategory
    read_time: Optional[str] = None


class BlogCreate(BlogBase):
    status: BlogStatus = BlogStatus.DRAFT


class BlogUpdate(BaseModel):
    title: Optional[str] = None
    excerpt: Optional[str] = None
    content: Optional[str] = None
    category: Optional[BlogCategory] = None
    read_time: Optional[str] = None
    status: Optional[BlogStatus] = None


class BlogInDB(BlogBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    status: BlogStatus = BlogStatus.DRAFT
    author_id: str
    author_name: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    published_at: Optional[datetime] = None


class BlogResponse(BlogBase):
    model_config = ConfigDict(extra="ignore")
    
    id: str
    status: BlogStatus
    author_id: str
    author_name: str
    created_at: datetime
    updated_at: datetime
    published_at: Optional[datetime] = None
