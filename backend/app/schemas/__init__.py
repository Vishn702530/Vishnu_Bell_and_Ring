from pydantic import BaseModel, EmailStr, Field, validator
from datetime import date, time, datetime
from typing import Optional, List
import uuid


class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str = Field(..., min_length=2, max_length=100)
    phone: Optional[str] = None
    
    @validator('password')
    def validate_password(cls, v):
        if not any(char.isupper() for char in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(char.isdigit() for char in v):
            raise ValueError('Password must contain at least one digit')
        return v

class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int

class RefreshTokenRequest(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    phone: Optional[str]
    avatar_url: Optional[str]
    is_active: bool
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None


class BirthDetailRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    date_of_birth: date
    time_of_birth: time
    place_of_birth: str = Field(..., min_length=2)
    is_primary: bool = False

class BirthDetailResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    full_name: str
    date_of_birth: date
    time_of_birth: time
    place_of_birth: str
    latitude: Optional[float]
    longitude: Optional[float]
    timezone: Optional[str]
    sun_sign: Optional[str]
    moon_sign: Optional[str]
    rising_sign: Optional[str]
    is_primary: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

class BirthDetailUpdate(BaseModel):
    full_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    time_of_birth: Optional[time] = None
    place_of_birth: Optional[str] = None
    is_primary: Optional[bool] = None


class HoroscopeRequest(BaseModel):
    birth_detail_id: uuid.UUID
    horoscope_type: str 
    prediction_date: Optional[date] = None

class HoroscopeResponse(BaseModel):
    id: uuid.UUID
    birth_detail_id: uuid.UUID
    horoscope_type: str
    date_generated: datetime
    valid_from: date
    valid_till: date
    prediction_text: str
    luck_score: int
    love_score: int
    career_score: int
    health_score: int
    lucky_numbers: Optional[List[int]]
    lucky_colors: Optional[List[str]]
    remedy_suggestions: Optional[dict]
    pdf_report_url: Optional[str]
    
    class Config:
        from_attributes = True

class HoroscopeListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[HoroscopeResponse]


class AstrologerProfileRequest(BaseModel):
    bio: Optional[str] = None
    specializations: Optional[List[str]] = None
    years_of_experience: int = 0
    hourly_rate: float = 0.0
    languages: Optional[List[str]] = None
    certifications: Optional[List[str]] = None

class AstrologerProfileResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    bio: Optional[str]
    specializations: Optional[List[str]]
    years_of_experience: int
    hourly_rate: float
    rating: float
    total_consultations: int
    is_verified: bool
    is_available: bool
    languages: Optional[List[str]]
    certifications: Optional[List[str]]
    
    class Config:
        from_attributes = True

class AstrologerListResponse(BaseModel):
    id: uuid.UUID
    user: UserResponse
    bio: Optional[str]
    years_of_experience: int
    hourly_rate: float
    rating: float
    total_consultations: int
    
    class Config:
        from_attributes = True


class BookingRequest(BaseModel):
    astrologer_id: uuid.UUID
    booking_date: date
    booking_time: time
    notes: Optional[str] = None

class BookingResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    astrologer_id: uuid.UUID
    booking_date: date
    booking_time: time
    duration_minutes: int
    status: str
    notes: Optional[str]
    meeting_link: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class BookingListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: List[BookingResponse]

class BookingReviewRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    review_text: Optional[str] = None


class PaymentRequest(BaseModel):
    amount: float = Field(..., gt=0)
    currency: str = "INR"
    payment_method: str
    booking_id: Optional[uuid.UUID] = None
    horoscope_id: Optional[uuid.UUID] = None

class PaymentResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    amount: float
    currency: str
    status: str
    gateway_transaction_id: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True

class PaymentVerificationRequest(BaseModel):
    order_id: str
    payment_id: str
    signature: str


class ApiResponse(BaseModel):
    success: bool
    status: int
    data: Optional[dict] = None
    message: str = ""
    error: Optional[str] = None

class PaginationParams(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)
