"""
Test suite for Decision Memory API
"""

import pytest
from uuid import uuid4
from datetime import datetime, timezone
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from main import app
from database import get_db, Base
from models import User, Decision, DecisionStatus
from schemas import UserCreate, DecisionCreate, OptionSchema


@pytest.fixture
async def db_session():
    """Create test database session"""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
        future=True,
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async_session_maker = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with async_session_maker() as session:
        yield session

    await engine.dispose()


@pytest.fixture
async def client(db_session):
    """Create test client"""
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_create_user(client):
    """Test user creation"""
    response = await client.post(
        "/api/users",
        json={
            "email": "test@example.com",
            "name": "Test User",
            "avatar_url": "https://example.com/avatar.jpg",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["name"] == "Test User"


@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check endpoint"""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@pytest.mark.asyncio
async def test_create_decision(client, db_session):
    """Test decision creation"""
    # Create user first
    user = User(
        email="test@example.com",
        name="Test User",
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    # Create decision
    response = await client.post(
        f"/api/decisions?user_id={user.id}",
        json={
            "title": "Test Decision",
            "context": "Test context",
            "chosen_option": {
                "description": "Option A",
                "pros": ["Pro 1"],
                "cons": ["Con 1"],
            },
            "confidence": 0.8,
            "tags": ["test"],
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test Decision"
    assert data["status"] == "ACTIVE"
    assert data["confidence"] == 0.8


@pytest.mark.asyncio
async def test_list_decisions(client, db_session):
    """Test listing decisions"""
    # Create user and decision
    user = User(email="test@example.com", name="Test User")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    decision = Decision(
        title="Test Decision",
        context="Test context",
        chosen_option={"description": "Option A"},
        rejected_options=[],
        owner_id=user.id,
        status=DecisionStatus.ACTIVE.value,
    )
    db_session.add(decision)
    await db_session.commit()

    response = await client.get("/api/decisions")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1
    assert len(data["items"]) >= 1


@pytest.mark.asyncio
async def test_search_decisions(client, db_session):
    """Test decision search"""
    user = User(email="test@example.com", name="Test User")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    decision = Decision(
        title="Pricing Decision",
        context="We need to choose pricing",
        chosen_option={"description": "$99/mo"},
        rejected_options=[],
        owner_id=user.id,
        status=DecisionStatus.ACTIVE.value,
    )
    db_session.add(decision)
    await db_session.commit()

    response = await client.get("/api/decisions/search?query=pricing")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
