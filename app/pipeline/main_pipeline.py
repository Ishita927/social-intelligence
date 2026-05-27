"""
Main pipeline orchestrates the complete intelligence workflow.
"""

from typing import List, Dict, Any, Optional
from app.core.logging import setup_logging
from app.core.database import db_connection
from app.services.profile_service import profile_discovery_service
from app.services.scraper_service import scraper_service
from app.services.nlp_service import nlp_service
from app.services.embedding_service import embedding_service
from app.services.personality_service import personality_service
from app.services.scoring_service import scoring_service
from app.services.matching_engine import matching_engine
from datetime import datetime
from bson import ObjectId

logger = setup_logging()

class IntelligencePipeline:
    """
    Main pipeline that orchestrates the complete workflow:
    
    1. Profile Discovery (SerpAPI) -> Find profiles
    2. Data Scraping (BeautifulSoup) -> Extract content
    3. NLP Analysis -> Sentiment & keywords
    4. Embedding Generation -> Vector representations
    5. Personality Analysis (Gemini) -> Traits analysis
    6. Scoring -> Multi-dimensional scoring
    7. Matching -> Find similar profiles
    8. Storage -> Save to MongoDB
    """
    
    @staticmethod
    async def discover_and_enrich_profiles(
        query: str,
        platform: str = "all",
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Step 1-5: Discovery to Personality Analysis
        """
        logger.info(f"🚀 Starting pipeline: query='{query}'")
        
        # Step 1: Discover profiles
        logger.info("STEP 1️⃣: Profile Discovery")
        raw_profiles = await profile_discovery_service.search_profiles(
            query, platform, limit
        )
        
        if not raw_profiles:
            logger.warning("No profiles found")
            return []
        
        enriched_profiles = []
        db = db_connection.get_database()
        
        for raw_profile in raw_profiles:
            try:
                # Step 2: Scrape profile data
                logger.info("STEP 2️⃣: Web Scraping")
                url = raw_profile.get("link", "")
                scraped_data = await scraper_service.scrape_profile_page(url)
                
                # Step 3: NLP Analysis
                logger.info("STEP 3️⃣: NLP Analysis")
                content = scraped_data.get("content", "") or raw_profile.get("snippet", "")
                nlp_result = await nlp_service.comprehensive_analysis(content)
                
                # Step 4: Generate Embeddings
                logger.info("STEP 4️⃣: Embedding Generation")
                embedding = await embedding_service.encode_text(
                    f"{raw_profile.get('title', '')} {content[:500]}"
                )
                
                # Step 5: Personality Analysis
                logger.info("STEP 5️⃣: Personality Analysis")
                personality = await personality_service.analyze_personality(content)
                
                # Construct enriched profile
                enriched_profile = {
                    "raw_data": raw_profile,
                    "scraped_data": scraped_data,
                    "nlp_analysis": nlp_result.dict() if nlp_result else {},
                    "embedding": embedding,
                    "personality": personality.dict() if personality else {},
                    "discovered_at": datetime.utcnow(),
                    "source_query": query
                }
                
                # Save to MongoDB
                result = await db.profiles.insert_one(enriched_profile)
                enriched_profile["_id"] = str(result.inserted_id)
                enriched_profiles.append(enriched_profile)
                
                logger.info(f"✓ Enriched profile: {raw_profile.get('title', 'Unknown')}")
                
            except Exception as e:
                logger.error(f"✗ Failed to enrich profile: {str(e)}")
                continue
        
        logger.info(f"✓ Pipeline Step 1-5 complete: {len(enriched_profiles)} profiles enriched")
        return enriched_profiles
    
    @staticmethod
    async def score_profiles(
        profiles: List[Dict[str, Any]],
        query: str
    ) -> List[Dict[str, Any]]:
        """
        Step 6: Score all profiles
        """
        logger.info("STEP 6️⃣: Comprehensive Scoring")
        
        scored_profiles = []
        db = db_connection.get_database()
        
        for profile in profiles:
            try:
                nlp_data = profile.get("nlp_analysis", {})
                
                # Calculate scores
                score_result = await scoring_service.calculate_overall_score(
                    query,
                    profile,
                    nlp_data,
                    similarity=0.7  # Default similarity
                )
                
                # Update profile with scores
                score_dict = score_result.dict()
                profile["scoring"] = score_dict
                
                # Save to MongoDB
                await db.profiles.update_one(
                    {"_id": ObjectId(profile["_id"])},
                    {"$set": {"scoring": score_dict}}
                )
                
                scored_profiles.append(profile)
                logger.info(f"✓ Scored profile: {score_result.overall_score:.1f}")
                
            except Exception as e:
                logger.error(f"✗ Scoring failed: {str(e)}")
                continue
        
        logger.info(f"✓ Step 6 complete: {len(scored_profiles)} profiles scored")
        return scored_profiles
    
    @staticmethod
    async def match_and_rank(
        query: str,
        profiles: List[Dict[str, Any]],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Step 7: Match and rank profiles
        """
        logger.info("STEP 7️⃣: Profile Matching & Ranking")
        
        # Find matches using embedding engine
        matches = await matching_engine.match_profiles(query, profiles, top_k)
        
        # Enrich with profile data
        matched_profiles = []
        for match in matches:
            profile = next((p for p in profiles if p["_id"] == match.profile_id), None)
            if profile:
                matched_profiles.append({
                    "profile": profile,
                    "match": match.dict(),
                    "rank": len(matched_profiles) + 1
                })
        
        logger.info(f"✓ Step 7 complete: {len(matched_profiles)} matches found")
        return matched_profiles
    
    @staticmethod
    async def complete_pipeline(
        query: str,
        platform: str = "all",
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        Execute complete pipeline.
        
        Summary of all 7 steps:
        1. Profile Discovery -> SerpAPI search
        2. Web Scraping -> BeautifulSoup extraction
        3. NLP Analysis -> Sentiment & keywords
        4. Embedding Generation -> Semantic vectors
        5. Personality Analysis -> Gemini AI
        6. Comprehensive Scoring -> Multi-signal scoring
        7. Matching & Ranking -> Similarity-based ranking
        """
        try:
            logger.info("="*50)
            logger.info("SOCIAL INTELLIGENCE PIPELINE INITIATED")
            logger.info("="*50)
            
            # Steps 1-5: Discovery and enrichment
            profiles = await IntelligencePipeline.discover_and_enrich_profiles(
                query, platform, limit
            )
            
            if not profiles:
                return {
                    "status": "failed",
                    "message": "No profiles found",
                    "results": []
                }
            
            # Step 6: Scoring
            scored_profiles = await IntelligencePipeline.score_profiles(
                profiles, query
            )
            
            # Step 7: Matching
            matched_results = await IntelligencePipeline.match_and_rank(
                query, scored_profiles
            )
            
            logger.info("="*50)
            logger.info("✓ PIPELINE COMPLETE")
            logger.info("="*50)
            
            return {
                "status": "success",
                "query": query,
                "total_processed": len(profiles),
                "matches_found": len(matched_results),
                "results": matched_results
            }
            
        except Exception as e:
            logger.error(f"✗ Pipeline failed: {str(e)}")
            return {
                "status": "error",
                "message": str(e),
                "results": []
            }

intelligence_pipeline = IntelligencePipeline()