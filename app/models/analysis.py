"""
Models for analysis results.
"""

from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from enum import Enum

class SentimentType(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"

class NLPAnalysisResult(BaseModel):
    """NLP analysis results"""
    sentiment: SentimentType
    confidence: float
    keywords: List[str]
    topics: List[str]
    language: str = "en"
    raw_scores: Dict[str, float] = {}

class PersonalityAnalysis(BaseModel):
    """Personality analysis results from Gemini"""
    traits: Dict[str, float]  # Big 5 traits
    communication_style: str
    expertise_areas: List[str]
    potential_interests: List[str]
    professional_level: str
    raw_analysis: Optional[str] = None

class ScoringResult(BaseModel):
    """Comprehensive scoring result"""
    profile_id: str
    engagement_score: float  # 0-100
    influence_score: float  # 0-100
    relevance_score: float  # 0-100
    overall_score: float  # 0-100
    breakdown: Dict[str, float]
    factors: Dict[str, str]  # Explanation of factors