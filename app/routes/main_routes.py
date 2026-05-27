"""
Main API routes for the intelligence system.
"""

from fastapi import APIRouter, Query, HTTPException, BackgroundTasks
from typing import Optional, List
from app.core.logging import setup_logging
from app.pipeline.main_pipeline import intelligence_pipeline
from app.core.database import db_connection

logger = setup_logging()
router = APIRouter(prefix="/api", tags=["intelligence"])

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "social-intelligence-api",
        "version": "1.0.0"
    }

@router.post("/search")
async def search_and_analyze(
    query: str = Query(..., min_length=1, description="Search query"),
    platform: str = Query("all", description="Social platform: twitter, linkedin, github, all"),
    limit: int = Query(10, ge=1, le=50, description="Number of profiles to discover"),
    background_tasks: BackgroundTasks = None
):
    """
    Execute complete intelligence pipeline.
    
    Steps:
    1. Discover profiles via SerpAPI
    2. Scrape profile data
    3. Perform NLP analysis
    4. Generate embeddings
    5. Analyze personality
    6. Calculate scores
    7. Match and rank profiles
    """
    logger.info(f"📥 Received search request: query='{query}'")
    
    try:
        result = await intelligence_pipeline.complete_pipeline(
            query, platform, limit
        )
        return result
    except Exception as e:
        logger.error(f"✗ Search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/profiles")
async def get_profiles(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    sort_by: str = Query("overall_score", description="Field to sort by")
):
    """Retrieve stored profiles with pagination"""
    logger.info(f"📥 Fetching profiles: skip={skip}, limit={limit}")
    
    try:
        db = db_connection.get_database()
        
        # Build sort order
        sort_order = -1 if "score" in sort_by else 1
        
        profiles = await db.profiles.find({}).sort(sort_by, sort_order).skip(skip).limit(limit).to_list(limit)
        total = await db.profiles.count_documents({})
        
        return {
            "total": total,
            "skip": skip,
            "limit": limit,
            "profiles": [str(p["_id"]) for p in profiles]  # Return just IDs
        }
    except Exception as e:
        logger.error(f"✗ Failed to fetch profiles: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/profiles/{profile_id}")
async def get_profile_details(profile_id: str):
    """Get detailed profile information"""
    logger.info(f"📥 Fetching profile details: {profile_id}")
    
    try:
        from bson import ObjectId
        db = db_connection.get_database()
        
        profile = await db.profiles.find_one({"_id": ObjectId(profile_id)})
        
        if not profile:
            raise HTTPException(status_code=404, detail="Profile not found")
        
        # Convert ObjectId to string for JSON serialization
        profile["_id"] = str(profile["_id"])
        return profile
    except Exception as e:
        logger.error(f"✗ Failed to fetch profile details: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics")
async def get_analytics():
    """Get system analytics"""
    logger.info("📊 Fetching analytics...")
    
    try:
        db = db_connection.get_database()
        
        total_profiles = await db.profiles.count_documents({})
        
        # Calculate average scores
        pipeline = [
            {"$group": {
                "_id": None,
                "avg_overall_score": {"$avg": "$scoring.overall_score"},
                "avg_engagement": {"$avg": "$scoring.engagement_score"},
                "avg_influence": {"$avg": "$scoring.influence_score"}
            }}
        ]
        
        stats = await db.profiles.aggregate(pipeline).to_list(1)
        
        return {
            "total_profiles": total_profiles,
            "statistics": stats[0] if stats else {}
        }
    except Exception as e:
        logger.error(f"✗ Failed to fetch analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))