"""
MongoDB database connection and management.
Uses motor for async operations.
"""

from motor.motor_asyncio import AsyncClient, AsyncDatabase
from app.core.config import settings
from app.core.logging import setup_logging
from typing import Optional

logger = setup_logging()

class MongoDBConnection:
    """MongoDB connection manager"""
    
    client: Optional[AsyncClient] = None
    db: Optional[AsyncDatabase] = None
    
    @classmethod
    async def connect(cls):
        """Establish MongoDB connection"""
        try:
            cls.client = AsyncClient(
                settings.MONGODB_URL,
                maxPoolSize=settings.MONGODB_POOL_SIZE,
                minPoolSize=1,
                serverSelectionTimeoutMS=5000
            )
            # Verify connection
            await cls.client.admin.command('ping')
            cls.db = cls.client[settings.DATABASE_NAME]
            
            logger.info(f"✓ MongoDB connected: {settings.DATABASE_NAME}")
        except Exception as e:
            logger.error(f"✗ MongoDB connection failed: {str(e)}")
            raise
    
    @classmethod
    async def disconnect(cls):
        """Close MongoDB connection"""
        if cls.client:
            cls.client.close()
            logger.info("✓ MongoDB disconnected")
    
    @classmethod
    def get_database(cls) -> AsyncDatabase:
        """Get database instance"""
        if cls.db is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return cls.db

# Global instance
db_connection = MongoDBConnection()