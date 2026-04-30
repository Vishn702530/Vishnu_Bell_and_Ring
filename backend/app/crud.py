from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from app.models import (
    User, BirthDetail, HoroscopeRecord, AstrologerProfile, 
    Booking, Payment, Notification, AdminActivity, UserType
)
from app.schemas import (
    UserRegisterRequest, BirthDetailRequest, HoroscopeRequest,
    AstrologerProfileRequest, BookingRequest, PaymentRequest
)
from app.utils.auth import hash_password
from typing import Optional, List
from uuid import UUID
from datetime import date, datetime


def create_user(db: Session, user_data: UserRegisterRequest) -> User:
    """Create a new user"""
    db_user = User(
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        full_name=user_data.full_name,
        phone=user_data.phone,
        user_type=UserType.USER
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email"""
    return db.query(User).filter(User.email == email).first()

def get_user_by_id(db: Session, user_id: UUID) -> Optional[User]:
    """Get user by ID"""
    # Convert UUID to string for comparison with String column
    user_id_str = str(user_id) if isinstance(user_id, UUID) else user_id
    return db.query(User).filter(User.id == user_id_str).first()

def update_user_last_login(db: Session, user_id: UUID):
    """Update user's last login timestamp"""
    user_id_str = str(user_id) if isinstance(user_id, UUID) else user_id
    db.query(User).filter(User.id == user_id_str).update({
        User.last_login: datetime.utcnow()
    })
    db.commit()

def update_user_verified(db: Session, user_id: UUID):
    """Mark user as verified"""
    db.query(User).filter(User.id == user_id).update({
        User.is_verified: True
    })
    db.commit()


def create_birth_detail(db: Session, user_id: UUID, birth_data: BirthDetailRequest) -> BirthDetail:
    """Create a new birth detail record"""
    user_id = str(user_id)
    if birth_data.is_primary:
        db.query(BirthDetail).filter(
            and_(BirthDetail.user_id == user_id, BirthDetail.is_primary == True)
        ).update({BirthDetail.is_primary: False})
    
    db_birth = BirthDetail(
        user_id=user_id,
        full_name=birth_data.full_name,
        date_of_birth=birth_data.date_of_birth,
        time_of_birth=birth_data.time_of_birth,
        place_of_birth=birth_data.place_of_birth,
        is_primary=birth_data.is_primary
    )
    db.add(db_birth)
    db.commit()
    db.refresh(db_birth)
    return db_birth

def get_birth_detail_by_id(db: Session, detail_id: UUID) -> Optional[BirthDetail]:
    """Get birth detail by ID"""
    detail_id_str = str(detail_id)
    return db.query(BirthDetail).filter(BirthDetail.id == detail_id_str).first()

def get_user_birth_details(db: Session, user_id: UUID, skip: int = 0, limit: int = 10) -> List[BirthDetail]:
    """Get all birth details for a user"""
    user_id = str(user_id)
    return db.query(BirthDetail).filter(
        BirthDetail.user_id == user_id
    ).offset(skip).limit(limit).all()

def get_user_primary_birth_detail(db: Session, user_id: UUID) -> Optional[BirthDetail]:
    """Get user's primary birth detail"""
    return db.query(BirthDetail).filter(
        and_(BirthDetail.user_id == user_id, BirthDetail.is_primary == True)
    ).first()

def update_birth_detail(db: Session, detail_id: UUID, birth_data: dict) -> Optional[BirthDetail]:
    """Update birth detail"""
    db_detail = db.query(BirthDetail).filter(BirthDetail.id == detail_id).first()
    if db_detail:
        for key, value in birth_data.items():
            if value is not None:
                setattr(db_detail, key, value)
        db.commit()
        db.refresh(db_detail)
    return db_detail

def delete_birth_detail(db: Session, detail_id: UUID) -> bool:
    """Delete birth detail"""
    db.query(BirthDetail).filter(BirthDetail.id == detail_id).delete()
    db.commit()
    return True


def create_horoscope(db: Session, horoscope_data: dict) -> HoroscopeRecord:
    """Create a new horoscope record"""
    db_horoscope = HoroscopeRecord(**horoscope_data)
    db.add(db_horoscope)
    db.commit()
    db.refresh(db_horoscope)
    return db_horoscope

def get_horoscope_by_id(db: Session, horoscope_id: UUID) -> Optional[HoroscopeRecord]:
    """Get horoscope by ID"""
    horoscope_id = str(horoscope_id)
    return db.query(HoroscopeRecord).filter(HoroscopeRecord.id == horoscope_id).first()

def get_user_horoscopes(db: Session, user_id: UUID, skip: int = 0, limit: int = 10) -> List[HoroscopeRecord]:
    """Get horoscopes for a user"""
    user_id = str(user_id)
    return db.query(HoroscopeRecord).filter(
        HoroscopeRecord.user_id == user_id
    ).order_by(desc(HoroscopeRecord.date_generated)).offset(skip).limit(limit).all()

def count_user_horoscopes(db: Session, user_id: UUID) -> int:
    """Count horoscopes for a user"""
    user_id = str(user_id)
    return db.query(HoroscopeRecord).filter(HoroscopeRecord.user_id == user_id).count()


def get_or_create_astrologer_profile(db: Session, user_id: UUID) -> AstrologerProfile:
    """Get or create astrologer profile"""
    profile = db.query(AstrologerProfile).filter(AstrologerProfile.user_id == user_id).first()
    if not profile:
        profile = AstrologerProfile(user_id=user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile

def update_astrologer_profile(db: Session, profile_id: UUID, profile_data: dict) -> Optional[AstrologerProfile]:
    """Update astrologer profile"""
    db_profile = db.query(AstrologerProfile).filter(AstrologerProfile.id == profile_id).first()
    if db_profile:
        for key, value in profile_data.items():
            if value is not None:
                setattr(db_profile, key, value)
        db.commit()
        db.refresh(db_profile)
    return db_profile

def get_astrologers(db: Session, skip: int = 0, limit: int = 10, 
                    specialization: Optional[str] = None, 
                    min_rating: float = 0) -> List[AstrologerProfile]:
    """Get astrologers with optional filters"""
    query = db.query(AstrologerProfile).filter(
        and_(
            AstrologerProfile.is_available == True,
            AstrologerProfile.rating >= min_rating
        )
    )
    
    if specialization:
        query = query.filter(
            AstrologerProfile.specializations.contains([specialization])
        )
    
    return query.offset(skip).limit(limit).all()


def create_booking(db: Session, booking_data: dict) -> Booking:
    """Create a new booking"""
    db_booking = Booking(**booking_data)
    db.add(db_booking)
    db.commit()
    db.refresh(db_booking)
    return db_booking

def get_booking_by_id(db: Session, booking_id: UUID) -> Optional[Booking]:
    """Get booking by ID"""
    return db.query(Booking).filter(Booking.id == booking_id).first()

def get_user_bookings(db: Session, user_id: UUID, skip: int = 0, limit: int = 10) -> List[Booking]:
    """Get bookings for a user"""
    return db.query(Booking).filter(
        Booking.user_id == user_id
    ).order_by(desc(Booking.created_at)).offset(skip).limit(limit).all()

def count_user_bookings(db: Session, user_id: UUID) -> int:
    """Count bookings for a user"""
    return db.query(Booking).filter(Booking.user_id == user_id).count()

def update_booking_status(db: Session, booking_id: UUID, status: str) -> Optional[Booking]:
    """Update booking status"""
    db_booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if db_booking:
        db_booking.status = status
        db_booking.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_booking)
    return db_booking

def update_booking(db: Session, booking_id: UUID, booking_data: dict) -> Optional[Booking]:
    """Update booking"""
    db_booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if db_booking:
        for key, value in booking_data.items():
            if value is not None:
                setattr(db_booking, key, value)
        db_booking.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_booking)
    return db_booking


def create_payment(db: Session, payment_data: dict) -> Payment:
    """Create a new payment record"""
    db_payment = Payment(**payment_data)
    db.add(db_payment)
    db.commit()
    db.refresh(db_payment)
    return db_payment

def get_payment_by_id(db: Session, payment_id: UUID) -> Optional[Payment]:
    """Get payment by ID"""
    return db.query(Payment).filter(Payment.id == payment_id).first()

def get_payment_by_gateway_id(db: Session, gateway_id: str) -> Optional[Payment]:
    """Get payment by gateway transaction ID"""
    return db.query(Payment).filter(Payment.gateway_transaction_id == gateway_id).first()

def update_payment_status(db: Session, payment_id: UUID, status: str, gateway_id: Optional[str] = None) -> Optional[Payment]:
    """Update payment status"""
    db_payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if db_payment:
        db_payment.status = status
        if gateway_id:
            db_payment.gateway_transaction_id = gateway_id
        db_payment.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_payment)
    return db_payment


def create_notification(db: Session, notification_data: dict) -> Notification:
    """Create a new notification"""
    db_notification = Notification(**notification_data)
    db.add(db_notification)
    db.commit()
    db.refresh(db_notification)
    return db_notification

def get_user_notifications(db: Session, user_id: UUID, skip: int = 0, limit: int = 20) -> List[Notification]:
    """Get notifications for a user"""
    return db.query(Notification).filter(
        Notification.user_id == user_id
    ).order_by(desc(Notification.created_at)).offset(skip).limit(limit).all()

def mark_notification_as_read(db: Session, notification_id: UUID) -> Optional[Notification]:
    """Mark notification as read"""
    db_notif = db.query(Notification).filter(Notification.id == notification_id).first()
    if db_notif:
        db_notif.is_read = True
        db.commit()
        db.refresh(db_notif)
    return db_notif
