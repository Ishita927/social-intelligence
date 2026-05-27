"""
Data models for social profiles.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class SocialProfileBase(BaseModel):
    """Base model for social profiles"""
    platform: str  # twitter, linkedin, github, etc.
    username: str
    profile_url: str
    bio: Optional[str] = None
    followers_count: Optional[int] = None
    following_count: Optional[int] = None
    verified: bool = False

class SocialProfile(SocialProfileBase):
    """Extended profile with analysis data"""
    raw_data: Dict[str, Any] = {}
    scraped_data: Dict[str, Any] = {}
    
    # Analysis results
    nlp_analysis: Optional[Dict[str, Any]] = None
    sentiment_analysis: Optional[Dict[str, Any]] = None
    personality_traits: Optional[Dict[str, Any]] = None
    
    # Metadata
    discovered_at: datetime = Field(default_factory=datetime.utcnow)
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    embedding: Optional[List[float]] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "platform": "twitter",
                "username": "example_user",
                "profile_url": "https://twitter.com/example_user",
                "bio": "Software Engineer",
                "followers_count": 1000
            }
        }

class ProfileMatch(BaseModel):
    """Profile matching result"""
    profile_id: str
    similarity_score: float
    matching_reason: str
    confidence: float
    metadata: Dict[str, Any] = {}