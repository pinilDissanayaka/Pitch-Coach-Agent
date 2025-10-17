from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class Language(str, Enum):
    SINHALA = "si"
    TAMIL = "ta"
    ENGLISH = "en"


class BusinessCategory(str, Enum):
    AGRICULTURE = "agriculture"
    CRAFTS = "crafts"
    FOOD = "food"
    TECHNOLOGY = "technology"
    RETAIL = "retail"
    SERVICES = "services"
    MANUFACTURING = "manufacturing"
    OTHER = "other"


class PitchRequest(BaseModel):
    text: str = Field(..., description="The pitch text in Sinhala, Tamil, or English")
    user_id: Optional[str] = Field(None, description="User ID of the entrepreneur")
    business_category: Optional[BusinessCategory] = Field(None, description="Business category")
    district: Optional[str] = Field(None, description="District location")

    class Config:
        json_schema_extra = {
            "example": {
                "text": "මම කෘෂිකාර්මික ව්‍යාපාරයක් සඳහා රුපියල් ලක්ෂ 5ක් අවශ්‍යයි",
                "user_id": "user123",
                "business_category": "agriculture",
                "district": "Hambantota"
            }
        }


class PitchSummary(BaseModel):
    purpose: str = Field(..., description="Purpose of the investment")
    amount_and_use: str = Field(..., description="Amount needed and how it will be used")
    timeline_and_outcome: str = Field(..., description="Expected timeline and outcome")
    original_language: str = Field(..., description="Detected language of original pitch")


class PitchResponse(BaseModel):
    original_text: str
    detected_language: str
    english_translation: str
    summary: PitchSummary
    audio_url: Optional[str] = Field(None, description="URL or path to generated audio")
    success: bool = True
    message: str = "Pitch processed successfully"


class InvestorProfile(BaseModel):
    investor_id: str
    name: str
    districts: List[str] = Field(..., description="Preferred districts for investment")
    categories: List[BusinessCategory] = Field(..., description="Preferred business categories")
    min_investment: float = Field(..., description="Minimum investment amount")
    max_investment: float = Field(..., description="Maximum investment amount")


class EntrepreneurProfile(BaseModel):
    user_id: str
    pitch_text: str
    business_category: BusinessCategory
    district: str
    requested_amount: float
    has_image: bool = False
    has_audio: bool = False
    completeness_score: float = Field(0.0, ge=0.0, le=100.0)


class MatchRequest(BaseModel):
    entrepreneur_profile: EntrepreneurProfile
    available_investors: Optional[List[InvestorProfile]] = None

    class Config:
        json_schema_extra = {
            "example": {
                "entrepreneur_profile": {
                    "user_id": "user123",
                    "pitch_text": "Starting organic vegetable farm",
                    "business_category": "agriculture",
                    "district": "Hambantota",
                    "requested_amount": 500000,
                    "has_image": True,
                    "has_audio": True,
                    "completeness_score": 90.0
                }
            }
        }


class InvestorMatch(BaseModel):
    investor_id: str
    investor_name: str
    match_score: float = Field(..., ge=0.0, le=100.0)
    reason: str
    matching_factors: List[str]


class MatchResponse(BaseModel):
    entrepreneur_id: str
    matches: List[InvestorMatch]
    success: bool = True
    message: str = "Matching completed successfully"
