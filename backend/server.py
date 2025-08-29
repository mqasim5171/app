from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, File, UploadFile
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import bcrypt
import jwt
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import smtplib

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI()
api_router = APIRouter(prefix="/api")

# JWT Secret
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-secret-key-here')
security = HTTPBearer()

# Helper function to create JWT token
def create_jwt_token(email: str) -> str:
    payload = {
        'email': email,
        'exp': datetime.now(timezone.utc).timestamp() + (24 * 60 * 60)  # 24 hours
    }
    return jwt.encode(payload, JWT_SECRET, algorithm='HS256')

# Helper function to verify JWT token
async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=['HS256'])
        email = payload.get('email')
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return email
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Models
class Project(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    image_url: str
    preview_url: Optional[str] = None
    category: str
    technologies: List[str]
    featured: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ProjectCreate(BaseModel):
    title: str
    description: str
    image_url: str
    preview_url: Optional[str] = None
    category: str
    technologies: List[str]
    featured: bool = False

class Testimonial(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    client_photo: str
    company: str
    text: str
    rating: int = Field(ge=1, le=5)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TestimonialCreate(BaseModel):
    client_name: str
    client_photo: str
    company: str
    text: str
    rating: int = Field(ge=1, le=5)

class Contact(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    company: Optional[str] = None
    project_details: str
    budget: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    read: bool = False

class ContactCreate(BaseModel):
    name: str
    email: EmailStr
    company: Optional[str] = None
    project_details: str
    budget: Optional[str] = None

class AdminLogin(BaseModel):
    email: str
    password: str

class AdminUser(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    password_hash: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Helper functions
def prepare_for_mongo(data):
    if isinstance(data.get('created_at'), datetime):
        data['created_at'] = data['created_at'].isoformat()
    return data

def parse_from_mongo(item):
    if isinstance(item.get('created_at'), str):
        item['created_at'] = datetime.fromisoformat(item['created_at'])
    return item

# Initialize admin user
@app.on_event("startup")
async def startup_event():
    # Check if admin user exists
    admin = await db.admins.find_one({"email": "admin@agency.com"})
    if not admin:
        # Create default admin user
        password_hash = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        admin_user = AdminUser(email="admin@agency.com", password_hash=password_hash)
        await db.admins.insert_one(prepare_for_mongo(admin_user.dict()))
        print("Default admin user created: admin@agency.com / admin123")

# Public Routes
@api_router.get("/")
async def root():
    return {"message": "Agency Website API"}

@api_router.get("/projects", response_model=List[Project])
async def get_projects(featured: bool = None):
    query = {}
    if featured is not None:
        query["featured"] = featured
    
    projects = await db.projects.find(query).to_list(length=None)
    return [Project(**parse_from_mongo(project)) for project in projects]

@api_router.get("/projects/{project_id}", response_model=Project)
async def get_project(project_id: str):
    project = await db.projects.find_one({"id": project_id})
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return Project(**parse_from_mongo(project))

@api_router.get("/testimonials", response_model=List[Testimonial])
async def get_testimonials():
    testimonials = await db.testimonials.find().to_list(length=None)
    return [Testimonial(**parse_from_mongo(testimonial)) for testimonial in testimonials]

@api_router.post("/contact", response_model=Contact)
async def create_contact(contact: ContactCreate):
    contact_dict = prepare_for_mongo(contact.dict())
    contact_obj = Contact(**contact_dict)
    await db.contacts.insert_one(prepare_for_mongo(contact_obj.dict()))
    return contact_obj

# Admin Routes
@api_router.post("/admin/login")
async def admin_login(login: AdminLogin):
    admin = await db.admins.find_one({"email": login.email})
    if not admin or not bcrypt.checkpw(login.password.encode('utf-8'), admin['password_hash'].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token(login.email)
    return {"token": token, "message": "Login successful"}

@api_router.get("/admin/dashboard", dependencies=[Depends(verify_token)])
async def get_dashboard():
    project_count = await db.projects.count_documents({})
    testimonial_count = await db.testimonials.count_documents({})
    contact_count = await db.contacts.count_documents({})
    unread_contacts = await db.contacts.count_documents({"read": False})
    
    return {
        "projects": project_count,
        "testimonials": testimonial_count,
        "contacts": contact_count,
        "unread_contacts": unread_contacts
    }

# Admin Project Management
@api_router.post("/admin/projects", response_model=Project, dependencies=[Depends(verify_token)])
async def create_project(project: ProjectCreate):
    project_dict = prepare_for_mongo(project.dict())
    project_obj = Project(**project_dict)
    await db.projects.insert_one(prepare_for_mongo(project_obj.dict()))
    return project_obj

@api_router.put("/admin/projects/{project_id}", response_model=Project, dependencies=[Depends(verify_token)])
async def update_project(project_id: str, project: ProjectCreate):
    project_dict = prepare_for_mongo(project.dict())
    result = await db.projects.update_one(
        {"id": project_id}, 
        {"$set": project_dict}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Project not found")
    
    updated_project = await db.projects.find_one({"id": project_id})
    return Project(**parse_from_mongo(updated_project))

@api_router.delete("/admin/projects/{project_id}", dependencies=[Depends(verify_token)])
async def delete_project(project_id: str):
    result = await db.projects.delete_one({"id": project_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"message": "Project deleted successfully"}

# Admin Testimonial Management
@api_router.post("/admin/testimonials", response_model=Testimonial, dependencies=[Depends(verify_token)])
async def create_testimonial(testimonial: TestimonialCreate):
    testimonial_dict = prepare_for_mongo(testimonial.dict())
    testimonial_obj = Testimonial(**testimonial_dict)
    await db.testimonials.insert_one(prepare_for_mongo(testimonial_obj.dict()))
    return testimonial_obj

@api_router.put("/admin/testimonials/{testimonial_id}", response_model=Testimonial, dependencies=[Depends(verify_token)])
async def update_testimonial(testimonial_id: str, testimonial: TestimonialCreate):
    testimonial_dict = prepare_for_mongo(testimonial.dict())
    result = await db.testimonials.update_one(
        {"id": testimonial_id}, 
        {"$set": testimonial_dict}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Testimonial not found")
    
    updated_testimonial = await db.testimonials.find_one({"id": testimonial_id})
    return Testimonial(**parse_from_mongo(updated_testimonial))

@api_router.delete("/admin/testimonials/{testimonial_id}", dependencies=[Depends(verify_token)])
async def delete_testimonial(testimonial_id: str):
    result = await db.testimonials.delete_one({"id": testimonial_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Testimonial not found")
    return {"message": "Testimonial deleted successfully"}

# Admin Contact Management
@api_router.get("/admin/contacts", response_model=List[Contact], dependencies=[Depends(verify_token)])
async def get_all_contacts():
    contacts = await db.contacts.find().sort("created_at", -1).to_list(length=None)
    return [Contact(**parse_from_mongo(contact)) for contact in contacts]

@api_router.put("/admin/contacts/{contact_id}/read", dependencies=[Depends(verify_token)])
async def mark_contact_read(contact_id: str):
    result = await db.contacts.update_one(
        {"id": contact_id}, 
        {"$set": {"read": True}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Contact not found")
    return {"message": "Contact marked as read"}

# Include router
app.include_router(api_router)

# CORS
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

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()