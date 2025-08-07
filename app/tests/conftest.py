import pytest
import asyncio
from typing import AsyncGenerator
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import get_db
from app.models import Base
from app.config import settings


# Test database URL
TEST_DATABASE_URL = settings.test_database_url.replace(
    "postgresql://", "postgresql+asyncpg://"
)

# Create test engine
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    async with test_engine.begin() as connection:
        # Create tables
        await connection.run_sync(Base.metadata.create_all)
        
        # Create session
        async with TestSessionLocal() as session:
            yield session
        
        # Drop tables after test
        await connection.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create a test HTTP client."""
    app.dependency_overrides[get_db] = lambda: db_session
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    
    app.dependency_overrides.clear()


@pytest.fixture
async def test_user_data():
    """Test user data."""
    return {
        "name": "Test User",
        "email": "test@example.com",
        "password": "TestPassword123"
    }


@pytest.fixture
async def test_trip_data():
    """Test trip data."""
    return {
        "name": "Test Trip",
        "description": "A test trip",
        "destination": "Test Destination",
        "start_date": "2024-06-01",
        "end_date": "2024-06-07",
        "currency_code": "USD",
        "budget": 1000.00
    }