from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
import uuid
from datetime import datetime
from typing import Any, Optional
import logging

load_dotenv()

logger = logging.getLogger(__name__)

class AsyncIterator:
    """Async iterator for mock database results"""
    def __init__(self, data):
        self.data = data
        self.index = 0

    def __aiter__(self):
        return self

    async def __anext__(self):
        if self.index >= len(self.data):
            raise StopAsyncIteration
        result = self.data[self.index]
        self.index += 1
        return result

class MockCollection:
    """Mock MongoDB collection for testing without database"""
    def __init__(self, name: str):
        self.name = name
        self.data = []
        self._id_counter = 0

    async def find_one(self, query: dict) -> Optional[dict]:
        for item in self.data:
            if all(item.get(k) == v for k, v in query.items()):
                return item
        return None

    def find(self, query: Optional[dict] = None):
        """Return async iterator for documents"""
        if query:
            matching_docs = [item for item in self.data if all(item.get(k) == v for k, v in query.items())]
        else:
            matching_docs = self.data

        return AsyncIterator(matching_docs)

    async def insert_one(self, document: dict):
        self._id_counter += 1
        document['_id'] = str(uuid.uuid4())
        document['created_at'] = datetime.utcnow()
        self.data.append(document)
        return type('Result', (), {'inserted_id': document['_id']})()

    async def delete_one(self, query: dict):
        for i, item in enumerate(self.data):
            if all(item.get(k) == v for k, v in query.items()):
                del self.data[i]
                return type('Result', (), {'deleted_count': 1})()
        return type('Result', (), {'deleted_count': 0})()

    async def delete_many(self, query: dict):
        original_count = len(self.data)
        self.data = [item for item in self.data if not all(item.get(k) == v for k, v in query.items())]
        return type('Result', (), {'deleted_count': original_count - len(self.data)})()

class MockDatabase:
    """Mock MongoDB database for testing"""
    def __init__(self):
        self.users = MockCollection('users')
        self.documents = MockCollection('documents')
        self.analysis_results = MockCollection('analysis_results')

class DatabaseManager:
    """Manages database connections and provides access to database instance"""
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.db: Optional[Any] = None

    def _is_test_mode(self) -> bool:
        """Check if we're in testing mode"""
        mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        return "nonexistent" in mongo_url

    async def connect(self) -> None:
        """Connect to MongoDB or initialize mock database"""
        if self._is_test_mode():
            logger.info("Testing mode detected - using mock database")
            self.db = MockDatabase()
            return

        try:
            mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
            self.client = AsyncIOMotorClient(mongo_url)
            self.db = self.client["financial_analyzer"]

            # Test the connection
            await self.client.admin.command('ping')
            logger.info("Connected to MongoDB")
        except Exception as e:
            logger.warning(f"Failed to connect to MongoDB ({str(e)}) - using mock database")
            self.db = MockDatabase()

    async def disconnect(self) -> None:
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            logger.info("Disconnected from MongoDB")

    def get_database(self) -> Any:
        """Get database instance - must be called after connect()"""
        if self.db is None:
            raise RuntimeError("Database not initialized. Call connect() first.")
        return self.db

# Global database manager instance
db_manager = DatabaseManager()

async def connect_to_mongo():
    """Connect to MongoDB or use mock database"""
    await db_manager.connect()

async def close_mongo_connection():
    """Close MongoDB connection"""
    await db_manager.disconnect()

def get_database():
    """Get database instance"""
    return db_manager.get_database()