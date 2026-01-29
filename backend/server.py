from fastapi import FastAPI, APIRouter
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from datetime import datetime, timezone

# Import routes
from routes import auth, leads, blogs, investors
from models import UserInDB, UserRole
from utils.auth import get_password_hash

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Set db for all routes
auth.set_db(db)
leads.set_db(db)
blogs.set_db(db)
investors.set_db(db)

# Create the main app
app = FastAPI(title="MetaCognixion API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Include route modules
api_router.include_router(auth.router)
api_router.include_router(leads.router)
api_router.include_router(blogs.router)
api_router.include_router(investors.router)


@api_router.get("/")
async def root():
    return {"message": "MetaCognixion API", "version": "1.0.0"}


@api_router.get("/health")
async def health_check():
    return {"status": "healthy"}


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def seed_admin_user():
    """Create initial admin user if not exists"""
    admin_email = "pramod.np@gritbyte.com"
    
    existing = await db.users.find_one({"email": admin_email})
    if not existing:
        admin = UserInDB(
            email=admin_email,
            name="Pramod NP",
            role=UserRole.ADMIN,
            hashed_password=get_password_hash("Gritbyte@2024!"),
            is_active=True
        )
        
        admin_dict = admin.model_dump()
        admin_dict['created_at'] = admin_dict['created_at'].isoformat()
        
        await db.users.insert_one(admin_dict)
        logger.info(f"Admin user created: {admin_email}")
    else:
        logger.info(f"Admin user already exists: {admin_email}")


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    await seed_admin_user()
    logger.info("Application started successfully")


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
