from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Security
SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60  # 30 days

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Helper Functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")
    
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

async def send_email_notification(to_email: str, subject: str, body: str):
    """Mock email sending - in production, use SMTP or email service"""
    try:
        # Log email instead of actually sending in development
        logger.info(f"Email notification: To={to_email}, Subject={subject}, Body={body}")
        # In production, configure SMTP settings and send real emails
    except Exception as e:
        logger.error(f"Failed to send email: {e}")


# Models
class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    name: str
    role: str  # "farmer" or "consumer"
    phone: Optional[str] = None
    location: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str
    phone: Optional[str] = None
    location: Optional[str] = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Crop(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    farmer_id: str
    farmer_name: str
    farmer_email: str
    farmer_phone: Optional[str] = None
    farmer_location: Optional[str] = None
    name: str
    description: str
    quantity: str
    unit: str
    price_per_unit: float
    available_from: str
    available_until: str
    status: str = "available"  # available, upcoming, sold_out
    image_url: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CropCreate(BaseModel):
    name: str
    description: str
    quantity: str
    unit: str
    price_per_unit: float
    available_from: str
    available_until: str
    status: str = "available"
    image_url: Optional[str] = None

class CropUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    quantity: Optional[str] = None
    unit: Optional[str] = None
    price_per_unit: Optional[float] = None
    available_from: Optional[str] = None
    available_until: Optional[str] = None
    status: Optional[str] = None
    image_url: Optional[str] = None

class Booking(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    crop_id: str
    crop_name: str
    consumer_id: str
    consumer_name: str
    consumer_email: str
    consumer_phone: Optional[str] = None
    farmer_id: str
    farmer_email: str
    quantity_requested: str
    message: Optional[str] = None
    status: str = "pending"  # pending, confirmed, cancelled, completed
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BookingCreate(BaseModel):
    crop_id: str
    quantity_requested: str
    message: Optional[str] = None

class BookingStatusUpdate(BaseModel):
    status: str

class Notification(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    title: str
    message: str
    type: str  # booking, update, alert
    read: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# Auth Routes
@api_router.post("/auth/register")
async def register(user_data: UserRegister):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user_dict = user_data.model_dump(exclude={"password"})
    user_obj = User(**user_dict)
    
    # Store user with hashed password
    doc = user_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    doc['password'] = hash_password(user_data.password)
    
    await db.users.insert_one(doc)
    
    # Create token
    token = create_access_token({"sub": user_obj.id, "role": user_obj.role})
    
    return {
        "token": token,
        "user": user_obj.model_dump()
    }

@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    # Find user
    user = await db.users.find_one({"email": credentials.email}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Verify password
    if not verify_password(credentials.password, user['password']):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Create token
    token = create_access_token({"sub": user['id'], "role": user['role']})
    
    # Remove password from response
    user.pop('password', None)
    
    return {
        "token": token,
        "user": user
    }

@api_router.get("/auth/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    current_user.pop('password', None)
    return current_user


# Crop Routes
@api_router.post("/crops", response_model=Crop)
async def create_crop(crop_data: CropCreate, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'farmer':
        raise HTTPException(status_code=403, detail="Only farmers can create crop listings")
    
    crop_dict = crop_data.model_dump()
    crop_dict['farmer_id'] = current_user['id']
    crop_dict['farmer_name'] = current_user['name']
    crop_dict['farmer_email'] = current_user['email']
    crop_dict['farmer_phone'] = current_user.get('phone')
    crop_dict['farmer_location'] = current_user.get('location')
    
    crop_obj = Crop(**crop_dict)
    
    doc = crop_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.crops.insert_one(doc)
    
    return crop_obj

@api_router.get("/crops", response_model=List[Crop])
async def get_crops(status: Optional[str] = None):
    query = {}
    if status:
        query['status'] = status
    
    crops = await db.crops.find(query, {"_id": 0}).to_list(1000)
    
    for crop in crops:
        if isinstance(crop['created_at'], str):
            crop['created_at'] = datetime.fromisoformat(crop['created_at'])
    
    return crops

@api_router.get("/crops/{crop_id}", response_model=Crop)
async def get_crop(crop_id: str):
    crop = await db.crops.find_one({"id": crop_id}, {"_id": 0})
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    
    if isinstance(crop['created_at'], str):
        crop['created_at'] = datetime.fromisoformat(crop['created_at'])
    
    return crop

@api_router.get("/crops/farmer/me", response_model=List[Crop])
async def get_my_crops(current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'farmer':
        raise HTTPException(status_code=403, detail="Only farmers can access this")
    
    crops = await db.crops.find({"farmer_id": current_user['id']}, {"_id": 0}).to_list(1000)
    
    for crop in crops:
        if isinstance(crop['created_at'], str):
            crop['created_at'] = datetime.fromisoformat(crop['created_at'])
    
    return crops

@api_router.put("/crops/{crop_id}", response_model=Crop)
async def update_crop(crop_id: str, crop_data: CropUpdate, current_user: dict = Depends(get_current_user)):
    crop = await db.crops.find_one({"id": crop_id}, {"_id": 0})
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    
    if crop['farmer_id'] != current_user['id']:
        raise HTTPException(status_code=403, detail="Not authorized to update this crop")
    
    update_data = crop_data.model_dump(exclude_unset=True)
    if update_data:
        await db.crops.update_one({"id": crop_id}, {"$set": update_data})
        crop.update(update_data)
    
    if isinstance(crop['created_at'], str):
        crop['created_at'] = datetime.fromisoformat(crop['created_at'])
    
    return crop

@api_router.delete("/crops/{crop_id}")
async def delete_crop(crop_id: str, current_user: dict = Depends(get_current_user)):
    crop = await db.crops.find_one({"id": crop_id}, {"_id": 0})
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    
    if crop['farmer_id'] != current_user['id']:
        raise HTTPException(status_code=403, detail="Not authorized to delete this crop")
    
    await db.crops.delete_one({"id": crop_id})
    
    return {"message": "Crop deleted successfully"}


# Booking Routes
@api_router.post("/bookings", response_model=Booking)
async def create_booking(booking_data: BookingCreate, current_user: dict = Depends(get_current_user)):
    if current_user['role'] != 'consumer':
        raise HTTPException(status_code=403, detail="Only consumers can create bookings")
    
    # Get crop details
    crop = await db.crops.find_one({"id": booking_data.crop_id}, {"_id": 0})
    if not crop:
        raise HTTPException(status_code=404, detail="Crop not found")
    
    # Create booking
    booking_dict = booking_data.model_dump()
    booking_dict['crop_name'] = crop['name']
    booking_dict['consumer_id'] = current_user['id']
    booking_dict['consumer_name'] = current_user['name']
    booking_dict['consumer_email'] = current_user['email']
    booking_dict['consumer_phone'] = current_user.get('phone')
    booking_dict['farmer_id'] = crop['farmer_id']
    booking_dict['farmer_email'] = crop['farmer_email']
    
    booking_obj = Booking(**booking_dict)
    
    doc = booking_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.bookings.insert_one(doc)
    
    # Create notification for farmer
    notification = Notification(
        user_id=crop['farmer_id'],
        title="New Booking Received!",
        message=f"{current_user['name']} has pre-booked {booking_data.quantity_requested} of your {crop['name']}",
        type="booking"
    )
    notif_doc = notification.model_dump()
    notif_doc['created_at'] = notif_doc['created_at'].isoformat()
    await db.notifications.insert_one(notif_doc)
    
    # Send email notification
    await send_email_notification(
        to_email=crop['farmer_email'],
        subject="New Booking on FarmConnect",
        body=f"You have received a new booking for {crop['name']} from {current_user['name']}. Quantity: {booking_data.quantity_requested}"
    )
    
    return booking_obj

@api_router.get("/bookings", response_model=List[Booking])
async def get_bookings(current_user: dict = Depends(get_current_user)):
    if current_user['role'] == 'consumer':
        bookings = await db.bookings.find({"consumer_id": current_user['id']}, {"_id": 0}).to_list(1000)
    else:
        bookings = await db.bookings.find({"farmer_id": current_user['id']}, {"_id": 0}).to_list(1000)
    
    for booking in bookings:
        if isinstance(booking['created_at'], str):
            booking['created_at'] = datetime.fromisoformat(booking['created_at'])
    
    return bookings

@api_router.put("/bookings/{booking_id}/status", response_model=Booking)
async def update_booking_status(booking_id: str, status_data: BookingStatusUpdate, current_user: dict = Depends(get_current_user)):
    booking = await db.bookings.find_one({"id": booking_id}, {"_id": 0})
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    if booking['farmer_id'] != current_user['id']:
        raise HTTPException(status_code=403, detail="Only the farmer can update booking status")
    
    await db.bookings.update_one({"id": booking_id}, {"$set": {"status": status_data.status}})
    booking['status'] = status_data.status
    
    # Create notification for consumer
    notification = Notification(
        user_id=booking['consumer_id'],
        title="Booking Status Updated",
        message=f"Your booking for {booking['crop_name']} has been {status_data.status}",
        type="update"
    )
    notif_doc = notification.model_dump()
    notif_doc['created_at'] = notif_doc['created_at'].isoformat()
    await db.notifications.insert_one(notif_doc)
    
    # Send email notification
    await send_email_notification(
        to_email=booking['consumer_email'],
        subject="Booking Status Update - FarmConnect",
        body=f"Your booking for {booking['crop_name']} has been {status_data.status}"
    )
    
    if isinstance(booking['created_at'], str):
        booking['created_at'] = datetime.fromisoformat(booking['created_at'])
    
    return booking


# Notification Routes
@api_router.get("/notifications", response_model=List[Notification])
async def get_notifications(current_user: dict = Depends(get_current_user)):
    notifications = await db.notifications.find({"user_id": current_user['id']}, {"_id": 0}).sort("created_at", -1).to_list(100)
    
    for notif in notifications:
        if isinstance(notif['created_at'], str):
            notif['created_at'] = datetime.fromisoformat(notif['created_at'])
    
    return notifications

@api_router.put("/notifications/{notification_id}/read")
async def mark_notification_read(notification_id: str, current_user: dict = Depends(get_current_user)):
    notification = await db.notifications.find_one({"id": notification_id}, {"_id": 0})
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    if notification['user_id'] != current_user['id']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.notifications.update_one({"id": notification_id}, {"$set": {"read": True}})
    
    return {"message": "Notification marked as read"}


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

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()