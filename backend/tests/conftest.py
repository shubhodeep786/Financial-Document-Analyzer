import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import connect_to_mongo, get_database
import os
import asyncio

# Set environment variable to use mock database for testing
os.environ["MONGODB_URL"] = "mongodb://nonexistent:27017"

@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Setup mock database for all tests"""
    # Run the async function in the event loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(connect_to_mongo())
    loop.close()

@pytest.fixture
def client():
    """Create test client with mock database"""
    return TestClient(app)

@pytest.fixture
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()