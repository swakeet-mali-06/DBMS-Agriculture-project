"""
Farmer management API routes
Handles farmer registration, authentication, and profile management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..db import get_db
from ..schemas import FarmerCreate, FarmerResponse, FarmerLogin, FarmerDashboardSummary, FarmerAnalysisHistory
from ..services.database_operations import DatabaseOperations
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
import os
from ..models import Farmer

router = APIRouter(prefix="/api/farmers", tags=["farmers"])

# JWT settings
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(data: dict, expires_delta: timedelta = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_farmer(token: str, db: Session = Depends(get_db)):
    """Get current farmer from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    db_ops = DatabaseOperations(db)
    farmer = db_ops.get_farmer_by_email(email)
    if farmer is None:
        raise credentials_exception
    return farmer


@router.post("/register", response_model=FarmerResponse, status_code=status.HTTP_201_CREATED)
def register_farmer(farmer: FarmerCreate, db: Session = Depends(get_db)):
    """Register a new farmer"""
    db_ops = DatabaseOperations(db)
    
    # Check if farmer already exists
    existing_farmer = db_ops.get_farmer_by_email(farmer.email)
    if existing_farmer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new farmer
    new_farmer = db_ops.create_farmer(farmer)
    return new_farmer


@router.post("/login")
def login_farmer(farmer_login: FarmerLogin, db: Session = Depends(get_db)):
    """Authenticate farmer and return access token"""
    db_ops = DatabaseOperations(db)
    
    # Get farmer by email
    farmer = db_ops.get_farmer_by_email(farmer_login.email)
    if not farmer or not db_ops.verify_password(farmer_login.password, farmer.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": farmer.email}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "farmer": FarmerResponse.from_orm(farmer)
    }


@router.get("/me", response_model=FarmerResponse)
def get_current_farmer_info(current_farmer: Farmer = Depends(get_current_farmer)):
    """Get current farmer information"""
    return FarmerResponse.from_orm(current_farmer)


@router.get("/{farmer_id}/dashboard", response_model=FarmerDashboardSummary)
def get_farmer_dashboard(farmer_id: int, db: Session = Depends(get_db)):
    """Get farmer dashboard summary"""
    db_ops = DatabaseOperations(db)
    dashboard = db_ops.get_farmer_dashboard_summary(farmer_id)
    
    if not dashboard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farmer not found"
        )
    
    return dashboard


@router.get("/{farmer_id}/history", response_model=list[FarmerAnalysisHistory])
def get_farmer_analysis_history(
    farmer_id: int, 
    limit: int = 10, 
    db: Session = Depends(get_db)
):
    """Get farmer's analysis history"""
    db_ops = DatabaseOperations(db)
    history = db_ops.get_analysis_history(farmer_id, limit)
    return history


@router.get("/{farmer_id}", response_model=FarmerResponse)
def get_farmer_by_id(farmer_id: int, db: Session = Depends(get_db)):
    """Get farmer by ID"""
    db_ops = DatabaseOperations(db)
    farmer = db_ops.get_farmer_by_id(farmer_id)
    
    if not farmer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Farmer not found"
        )
    
    return farmer
