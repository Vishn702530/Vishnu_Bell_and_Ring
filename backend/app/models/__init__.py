import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Boolean, Integer, Float, JSON, ForeignKey, Text, Date, Time, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum
from app.database import Base

class UserType(str, enum.Enum):
    USER = "user"
    ASTROLOGER = "astrologer"
    ADMIN = "admin"

class HoroscopeType(str, enum.Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"

class BookingStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    SUCCESS = "success"
    FAILED = "failed"
    REFUNDED = "refunded"

class PaymentMethod(str, enum.Enum):
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    UPI = "upi"
    WALLET = "wallet"

class User(Base):
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    user_type = Column(SQLEnum(UserType), default=UserType.USER, nullable=False)
    is_active = Column(Boolean, default=True, index=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    birth_details = relationship("BirthDetail", back_populates="user", cascade="all, delete-orphan")
    horoscope_records = relationship("HoroscopeRecord", back_populates="user", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="user", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="user", cascade="all, delete-orphan")
    astrologer_profile = relationship("AstrologerProfile", back_populates="user", uselist=False)
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")

class BirthDetail(Base):
    __tablename__ = "birth_details"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    full_name = Column(String, nullable=False)
    date_of_birth = Column(Date, nullable=False)
    time_of_birth = Column(Time, nullable=False)
    place_of_birth = Column(String, nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    timezone = Column(String, nullable=True)
    sun_sign = Column(String, nullable=True)
    moon_sign = Column(String, nullable=True)
    rising_sign = Column(String, nullable=True)
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = relationship("User", back_populates="birth_details")
    horoscope_records = relationship("HoroscopeRecord", back_populates="birth_detail", cascade="all, delete-orphan")

class HoroscopeRecord(Base):
    __tablename__ = "horoscope_records"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    birth_detail_id = Column(String(36), ForeignKey("birth_details.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    horoscope_type = Column(SQLEnum(HoroscopeType), nullable=False, index=True)
    date_generated = Column(DateTime, default=datetime.utcnow, index=True)
    valid_from = Column(Date, nullable=False)
    valid_till = Column(Date, nullable=False)
    prediction_text = Column(Text, nullable=False)
    luck_score = Column(Integer, default=50)
    love_score = Column(Integer, default=50)
    career_score = Column(Integer, default=50)
    health_score = Column(Integer, default=50)
    lucky_numbers = Column(JSON, nullable=True)
    lucky_colors = Column(JSON, nullable=True)
    remedy_suggestions = Column(JSON, nullable=True)
    pdf_report_url = Column(String, nullable=True)
    expires_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Relationships
    birth_detail = relationship("BirthDetail", back_populates="horoscope_records")
    user = relationship("User", back_populates="horoscope_records")

class AstrologerProfile(Base):
    __tablename__ = "astrologer_profiles"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    bio = Column(Text, nullable=True)
    specializations = Column(JSON, nullable=True)
    years_of_experience = Column(Integer, default=0)
    hourly_rate = Column(Float, default=0.0)
    rating = Column(Float, default=0.0)
    total_consultations = Column(Integer, default=0)
    is_verified = Column(Boolean, default=False)
    is_available = Column(Boolean, default=True)
    available_slots = Column(JSON, nullable=True)
    languages = Column(JSON, nullable=True)
    certifications = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="astrologer_profile")
    bookings = relationship("Booking", back_populates="astrologer")

class Booking(Base):
    __tablename__ = "bookings"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    astrologer_id = Column(String(36), ForeignKey("astrologer_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    booking_date = Column(Date, nullable=False, index=True)
    booking_time = Column(Time, nullable=False)
    duration_minutes = Column(Integer, default=60)
    status = Column(SQLEnum(BookingStatus), default=BookingStatus.PENDING, index=True)
    notes = Column(Text, nullable=True)
    meeting_link = Column(String, nullable=True)
    rating_given = Column(Integer, nullable=True)
    review_text = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="bookings")
    astrologer = relationship("AstrologerProfile", back_populates="bookings")
    payment = relationship("Payment", back_populates="booking", uselist=False)

class Payment(Base):
    __tablename__ = "payments"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    booking_id = Column(String(36), ForeignKey("bookings.id", ondelete="SET NULL"), nullable=True)
    horoscope_id = Column(String(36), ForeignKey("horoscope_records.id", ondelete="SET NULL"), nullable=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="INR")
    payment_method = Column(SQLEnum(PaymentMethod), nullable=False)
    payment_gateway = Column(String, nullable=False)
    gateway_transaction_id = Column(String, unique=True, nullable=True)
    status = Column(SQLEnum(PaymentStatus), default=PaymentStatus.PENDING, index=True)
    receipt_url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    refunded_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="payments")
    booking = relationship("Booking", back_populates="payment")

class AdminActivity(Base):
    __tablename__ = "admin_activities"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    admin_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    activity_type = Column(String, nullable=False)
    resource_type = Column(String, nullable=False)
    resource_id = Column(String(36), nullable=True)
    changes = Column(JSON, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    status = Column(String, default="success")

class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    notification_type = Column(String, nullable=False)  
    title = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    related_resource_id = Column(String(36), nullable=True)
    is_read = Column(Boolean, default=False, index=True)
    delivery_status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    sent_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="notifications")
