from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    BirthDetailRequest, BirthDetailResponse, BirthDetailUpdate,
    HoroscopeRequest, HoroscopeResponse, HoroscopeListResponse, ApiResponse
)
from app.api.routes.auth import get_current_user
from app.crud import (
    create_birth_detail, get_birth_detail_by_id, get_user_birth_details,
    get_user_primary_birth_detail, update_birth_detail, delete_birth_detail,
    create_horoscope, get_horoscope_by_id, get_user_horoscopes, count_user_horoscopes
)
from app.config import settings
import requests
from datetime import datetime, date, timedelta
from uuid import UUID
import json
import redis
import random
router = APIRouter(prefix="/api/v1", tags=["Birth Details & Horoscope"])
redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)


@router.post("/users/{user_id}/birth-details", response_model=ApiResponse)
def create_user_birth_detail(
    user_id: UUID,
    birth_data: BirthDetailRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create birth detail for user"""
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    db_birth = create_birth_detail(db, user_id, birth_data)
    
    db_birth.sun_sign = calculate_sun_sign(birth_data.date_of_birth)
    db_birth.moon_sign = "Moon Sign TBD"
    db_birth.rising_sign = "Rising Sign TBD"
    db.commit()
    
    return ApiResponse(
        success=True,
        status=201,
        data={
            "id": str(db_birth.id),
            "full_name": db_birth.full_name,
            "date_of_birth": db_birth.date_of_birth.isoformat(),
            "time_of_birth": db_birth.time_of_birth.isoformat(),
            "place_of_birth": db_birth.place_of_birth,
            "sun_sign": db_birth.sun_sign,
            "moon_sign": db_birth.moon_sign,
            "rising_sign": db_birth.rising_sign
        },
        message="Birth detail created successfully"
    )

@router.get("/users/{user_id}/birth-details", response_model=ApiResponse)
def get_user_birth_details_list(
    user_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    user_id = str(user_id)
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    skip = (page - 1) * page_size
    birth_details = get_user_birth_details(db, user_id, skip, page_size)
    
    return ApiResponse(
        success=True,
        status=200,
        data={
            "items": [
                {
                    "id": str(bd.id),
                    "full_name": bd.full_name,
                    "date_of_birth": bd.date_of_birth.isoformat(),
                    "time_of_birth": bd.time_of_birth.isoformat(),
                    "place_of_birth": bd.place_of_birth,
                    "sun_sign": bd.sun_sign,
                    "is_primary": bd.is_primary
                }
                for bd in birth_details
            ],
            "page": page,
            "page_size": page_size
        },
        message="Birth details retrieved"
    )

@router.get("/birth-details/{detail_id}", response_model=ApiResponse)
def get_birth_detail(
    detail_id: UUID,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    birth_detail = get_birth_detail_by_id(db, detail_id)
    
    if not birth_detail:
        raise HTTPException(status_code=404, detail="Birth detail not found")
    
    # Verify ownership
    if birth_detail.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    return ApiResponse(
        success=True,
        status=200,
        data={
            "id": str(birth_detail.id),
            "full_name": birth_detail.full_name,
            "date_of_birth": birth_detail.date_of_birth.isoformat(),
            "time_of_birth": birth_detail.time_of_birth.isoformat(),
            "place_of_birth": birth_detail.place_of_birth,
            "latitude": birth_detail.latitude,
            "longitude": birth_detail.longitude,
            "timezone": birth_detail.timezone,
            "sun_sign": birth_detail.sun_sign,
            "moon_sign": birth_detail.moon_sign,
            "rising_sign": birth_detail.rising_sign,
            "is_primary": birth_detail.is_primary,
            "created_at": birth_detail.created_at.isoformat()
        },
        message="Birth detail retrieved"
    )

@router.put("/birth-details/{detail_id}", response_model=ApiResponse)
def update_user_birth_detail(
    detail_id: UUID,
    birth_data: BirthDetailUpdate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update birth detail"""
    birth_detail = get_birth_detail_by_id(db, detail_id)
    
    if not birth_detail:
        raise HTTPException(status_code=404, detail="Birth detail not found")
    
    # Verify ownership
    if birth_detail.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    # Update
    update_data = birth_data.model_dump(exclude_unset=True)
    updated_detail = update_birth_detail(db, detail_id, update_data)
    
    return ApiResponse(
        success=True,
        status=200,
        data={
            "id": str(updated_detail.id),
            "full_name": updated_detail.full_name,
            "date_of_birth": updated_detail.date_of_birth.isoformat(),
            "sun_sign": updated_detail.sun_sign
        },
        message="Birth detail updated successfully"
    )

@router.delete("/birth-details/{detail_id}", response_model=ApiResponse)
def delete_user_birth_detail(
    detail_id: UUID,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    birth_detail = get_birth_detail_by_id(db, detail_id)
    
    if not birth_detail:
        raise HTTPException(status_code=404, detail="Birth detail not found")
    
    # Verify ownership
    if birth_detail.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    delete_birth_detail(db, detail_id)
    
    return ApiResponse(
        success=True,
        status=200,
        data={},
        message="Birth detail deleted successfully"
    )


@router.post("/horoscope/generate", response_model=ApiResponse)
def generate_horoscope(
    horoscope_req: HoroscopeRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    
    # Get birth detail
    birth_detail = get_birth_detail_by_id(db, horoscope_req.birth_detail_id)
    if not birth_detail:
        raise HTTPException(status_code=404, detail="Birth detail not found")
    
    # Verify ownership
    if str(birth_detail.user_id) != str(current_user.id):
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    # Cache key
    cache_key = f"horoscope:{current_user.id}:{horoscope_req.birth_detail_id}:{horoscope_req.horoscope_type}"
    
    cached = None
    try:
        cached = redis_client.get(cache_key)
    except:
        pass

    if cached:
        return ApiResponse(
            success=True,
            status=200,
            data=json.loads(cached),
            message="Horoscope retrieved (from cache)"
        )
    
    # Date logic
    prediction_date = horoscope_req.prediction_date or date.today()
    valid_from = prediction_date

    type_ = horoscope_req.horoscope_type.lower()  

    if type_ == "daily":
        valid_till = valid_from + timedelta(days=1)
    elif type_ == "weekly":
        valid_till = valid_from + timedelta(weeks=1)
    elif type_ == "monthly":
        valid_till = valid_from + timedelta(days=30)
    else:
        valid_till = valid_from + timedelta(days=365)

    seed = f"{current_user.id}-{horoscope_req.birth_detail_id}-{valid_from}-{type_}"
    random.seed(seed)
    remedies = get_remedies(birth_detail.sun_sign)
    remedy_suggestions = {
    "mantra": random.choice(remedies["mantras"]),
    "gemstone": random.choice(remedies["gemstones"]),
    "day": random.choice(remedies["days"])
}

    luck_score = random.randint(60, 95)
    love_score = random.randint(60, 95)
    career_score = random.randint(60, 95)
    health_score = random.randint(60, 95)

    lucky_numbers = random.sample(range(1, 50), 3)
    lucky_colors = random.sample(
        ["Red", "Blue", "Green", "Yellow", "Purple", "Orange", "White"], 3
    )

    horoscope_data = {
        "birth_detail_id": str(horoscope_req.birth_detail_id),
        "user_id": str(current_user.id),
        "horoscope_type": type_,
        "valid_from": valid_from,
        "valid_till": valid_till,
        "prediction_text": generate_placeholder_prediction(
            birth_detail.sun_sign,
            type_
        ),
        "luck_score": luck_score,
        "love_score": love_score,
        "career_score": career_score,
        "health_score": health_score,
        "lucky_numbers": lucky_numbers,
        "lucky_colors": lucky_colors,
        "remedy_suggestions": remedy_suggestions
    }
    
    db_horoscope = create_horoscope(db, horoscope_data)
    
    response_data = {
        "id": str(db_horoscope.id),
        "horoscope_type": db_horoscope.horoscope_type,
        "valid_from": db_horoscope.valid_from.isoformat(),
        "valid_till": db_horoscope.valid_till.isoformat(),
        "prediction_text": db_horoscope.prediction_text,
        "luck_score": db_horoscope.luck_score,
        "love_score": db_horoscope.love_score,
        "career_score": db_horoscope.career_score,
        "health_score": db_horoscope.health_score,
        "lucky_numbers": db_horoscope.lucky_numbers,
        "lucky_colors": db_horoscope.lucky_colors,
        "remedy_suggestions": db_horoscope.remedy_suggestions
    }

    try:
        redis_client.setex(cache_key, 86400, json.dumps(response_data))
    except:
        pass

    return ApiResponse(
        success=True,
        status=201,
        data=response_data,
        message="Horoscope generated successfully"
    )
@router.get("/horoscope/{horoscope_id}", response_model=ApiResponse)
def get_horoscope(
    horoscope_id: UUID,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific horoscope"""
    horoscope = get_horoscope_by_id(db, horoscope_id)
    
    if not horoscope:
        raise HTTPException(status_code=404, detail="Horoscope not found")
    
    if horoscope.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    return ApiResponse(
        success=True,
        status=200,
        data={
            "id": str(horoscope.id),
            "horoscope_type": horoscope.horoscope_type,
            "valid_from": horoscope.valid_from.isoformat(),
            "valid_till": horoscope.valid_till.isoformat(),
            "prediction_text": horoscope.prediction_text,
            "luck_score": horoscope.luck_score,
            "love_score": horoscope.love_score,
            "career_score": horoscope.career_score,
            "health_score": horoscope.health_score,
            "lucky_numbers": horoscope.lucky_numbers,
            "lucky_colors": horoscope.lucky_colors,
            "remedy_suggestions": horoscope.remedy_suggestions,
            "created_at": horoscope.created_at.isoformat()
        },
        message="Horoscope retrieved"
    )

@router.get("/users/{user_id}/horoscope/history", response_model=ApiResponse)
def get_horoscope_history(
    user_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get horoscope history for user"""
    # Verify ownership
    if str(current_user.id) != str(user_id):
        raise HTTPException(status_code=403, detail="Unauthorized")
    
    skip = (page - 1) * page_size
    horoscopes = get_user_horoscopes(db, user_id, skip, page_size)
    total = count_user_horoscopes(db, user_id)
    
    return ApiResponse(
        success=True,
        status=200,
        data={
            "items": [
                {
                    "id": str(h.id),
                    "horoscope_type": h.horoscope_type,
                    "valid_from": h.valid_from.isoformat(),
                    "luck_score": h.luck_score,
                    "created_at": h.created_at.isoformat()
                }
                for h in horoscopes
            ],
            "page": page,
            "page_size": page_size,
            "total": total
        },
        message="Horoscope history retrieved"
    )


def calculate_sun_sign(date_of_birth: date) -> str:
    """Calculate sun sign based on birth date (simplified)"""
    month = date_of_birth.month
    day = date_of_birth.day
    
    signs = {
        (1, 20): "Aquarius", (2, 19): "Pisces",
        (3, 21): "Aries", (4, 20): "Taurus",
        (5, 21): "Gemini", (6, 21): "Cancer",
        (7, 23): "Leo", (8, 23): "Virgo",
        (9, 23): "Libra", (10, 23): "Scorpio",
        (11, 22): "Sagittarius", (12, 22): "Capricorn"
    }
    
    for (m, d), sign in signs.items():
        if (month == m and day >= d) or (month == m + 1 and day < d):
            return sign
    
    return "Capricorn"

def generate_placeholder_prediction(sun_sign: str, horoscope_type: str) -> str:
    """Generate placeholder prediction text"""
    predictions = {
        "daily": f"Dear {sun_sign}, today brings new opportunities and positive energy. Focus on your goals and maintain optimism throughout the day.",
        "weekly": f"This week, {sun_sign} natives can expect interesting developments in their professional and personal life. Stay adaptable and open to changes.",
        "monthly": f"During this month, {sun_sign} experiences a favorable planetary alignment. It's a great time for new beginnings and important decisions.",
        "yearly": f"In the coming year, {sun_sign} will face both challenges and opportunities. Your perseverance will lead to significant achievements."
    }
    return predictions.get(horoscope_type, "Horoscope text not available")


def get_remedies(sun_sign: str):
    remedies_map = {
        "Aries": {
            "mantras": ["Om Mangalaya Namah", "Om Hanumate Namah"],
            "gemstones": ["Red Coral"],
            "days": ["Tuesday"]
        },
        "Taurus": {
            "mantras": ["Om Shukraya Namah"],
            "gemstones": ["Diamond", "White Sapphire"],
            "days": ["Friday"]
        },
        "Gemini": {
            "mantras": ["Om Budhaya Namah"],
            "gemstones": ["Emerald"],
            "days": ["Wednesday"]
        },
        "Cancer": {
            "mantras": ["Om Chandraya Namah"],
            "gemstones": ["Pearl"],
            "days": ["Monday"]
        },
        "Leo": {
            "mantras": ["Om Suryaya Namah"],
            "gemstones": ["Ruby"],
            "days": ["Sunday"]
        },
        "Virgo": {
            "mantras": ["Om Budhaya Namah"],
            "gemstones": ["Emerald"],
            "days": ["Wednesday"]
        },
        "Libra": {
            "mantras": ["Om Shukraya Namah"],
            "gemstones": ["Diamond"],
            "days": ["Friday"]
        },
        "Scorpio": {
            "mantras": ["Om Mangalaya Namah"],
            "gemstones": ["Red Coral"],
            "days": ["Tuesday"]
        },
        "Sagittarius": {
            "mantras": ["Om Gurave Namah"],
            "gemstones": ["Yellow Sapphire"],
            "days": ["Thursday"]
        },
        "Capricorn": {
            "mantras": ["Om Shanicharaya Namah"],
            "gemstones": ["Blue Sapphire"],
            "days": ["Saturday"]
        },
        "Aquarius": {
            "mantras": ["Om Shanicharaya Namah"],
            "gemstones": ["Blue Sapphire"],
            "days": ["Saturday"]
        },
        "Pisces": {
            "mantras": ["Om Gurave Namah"],
            "gemstones": ["Yellow Sapphire"],
            "days": ["Thursday"]
        }
    }

    return remedies_map.get(sun_sign, {
        "mantras": ["Om Namah Shivaya"],
        "gemstones": ["Ruby"],
        "days": ["Sunday"]
    })