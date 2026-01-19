import logging
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from uuid import UUID
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List

from config import settings
from database import get_db, init_db, close_db
from models import User, DecisionStatus
from schemas import (
    UserCreate, UserResponse,
    DecisionCreate, DecisionUpdate, DecisionResponse, DecisionDetailResponse,
    AIExtractionRequest, AIExtractionResponse,
    SearchQuery,
)
from services import DecisionService
from ai_service import (
    extract_decision_from_context,
    generate_decision_question_answer,
    recommend_similar_decisions,
)

# Setup logging
logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management"""
    # Startup
    logger.info("Initializing database...")
    await init_db()
    logger.info("Application started")
    yield
    # Shutdown
    logger.info("Closing database connections...")
    await close_db()
    logger.info("Application shutdown")


# Create FastAPI app
app = FastAPI(
    title="Decision Memory OS API",
    description="Event-sourced decision capture and reasoning system",
    version="1.0.0",
    lifespan=lifespan,
)

# Setup CORS
cors_origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "chrome-extension://*",  # Allow Chrome extensions
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Health Check
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


# ============================================================================
# User Endpoints
# ============================================================================

@app.post("/api/users", response_model=UserResponse, tags=["Users"])
async def create_user(user_data: UserCreate, session: AsyncSession = Depends(get_db)):
    """Create a new user"""
    try:
        user = User(
            email=user_data.email,
            name=user_data.name,
            avatar_url=user_data.avatar_url,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        return UserResponse.model_validate(user)
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/users/{user_id}", response_model=UserResponse, tags=["Users"])
async def get_user(user_id: UUID, session: AsyncSession = Depends(get_db)):
    """Get user by ID"""
    try:
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse.model_validate(user)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


# ============================================================================
# Decision Endpoints
# ============================================================================

@app.post("/api/decisions", response_model=DecisionResponse, tags=["Decisions"])
async def create_decision(
    decision_data: DecisionCreate,
    user_id: UUID = Query(..., description="User ID creating the decision"),
    session: AsyncSession = Depends(get_db),
):
    """Create a new decision with optional assumptions"""
    try:
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        decision = await DecisionService.create_decision(session, user, decision_data)
        return DecisionResponse.model_validate(decision)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating decision: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/decisions/{decision_id}", response_model=DecisionDetailResponse, tags=["Decisions"])
async def get_decision(decision_id: UUID, session: AsyncSession = Depends(get_db)):
    """Get a specific decision with full history"""
    try:
        decision = await DecisionService.get_decision(session, decision_id, include_events=True)
        if not decision:
            raise HTTPException(status_code=404, detail="Decision not found")
        return DecisionDetailResponse.model_validate(decision)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching decision: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/decisions", response_model=dict, tags=["Decisions"])
async def list_decisions(
    user_id: Optional[UUID] = Query(None),
    status: Optional[List[str]] = Query(None),
    tags: Optional[List[str]] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    session: AsyncSession = Depends(get_db),
):
    """List decisions with optional filtering"""
    try:
        status_enums = [DecisionStatus(s) for s in status] if status else None
        result = await DecisionService.list_decisions(
            session, user_id, status_enums, tags, skip, limit
        )
        return {
            "total": result.total,
            "items": [item.model_dump() for item in result.items],
            "skip": skip,
            "limit": limit,
        }
    except Exception as e:
        logger.error(f"Error listing decisions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.put("/api/decisions/{decision_id}", response_model=DecisionResponse, tags=["Decisions"])
async def update_decision(
    decision_id: UUID,
    update_data: DecisionUpdate,
    user_id: UUID = Query(...),
    session: AsyncSession = Depends(get_db),
):
    """Update a decision"""
    try:
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        decision = await DecisionService.update_decision(session, decision_id, user, update_data)
        return DecisionResponse.model_validate(decision)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating decision: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/decisions/{decision_id}/invalidate", response_model=DecisionResponse, tags=["Decisions"])
async def invalidate_decision(
    decision_id: UUID,
    reason: str = Query(""),
    user_id: UUID = Query(...),
    session: AsyncSession = Depends(get_db),
):
    """Mark a decision as invalidated"""
    try:
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        decision = await DecisionService.invalidate_decision(session, decision_id, user, reason)
        return DecisionResponse.model_validate(decision)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error invalidating decision: {e}")
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/decisions/{decision_id}/at-time", tags=["Decisions"])
async def get_decision_at_time(
    decision_id: UUID,
    timestamp: datetime,
    session: AsyncSession = Depends(get_db),
):
    """Get decision state at a specific point in time (temporal query)"""
    try:
        state = await DecisionService.get_decision_at_time(session, decision_id, timestamp)
        if not state:
            raise HTTPException(status_code=404, detail="Decision not found at that time")
        return {"decision_id": decision_id, "timestamp": timestamp, "state": state}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching decision at time: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/api/decisions/{decision_id}/question", tags=["Decisions"])
async def ask_about_decision(
    decision_id: UUID,
    question: str = Query(...),
    session: AsyncSession = Depends(get_db),
):
    """Ask a question about why a decision was made"""
    try:
        decision = await DecisionService.get_decision(session, decision_id)
        if not decision:
            raise HTTPException(status_code=404, detail="Decision not found")

        answer = await generate_decision_question_answer(
            decision.title, decision.context, question
        )
        return {
            "decision_id": decision_id,
            "question": question,
            "answer": answer,
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating answer: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate answer")


@app.get("/api/decisions/search", response_model=dict, tags=["Decisions"])
async def search_decisions(
    query: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=50),
    skip: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_db),
):
    """Search decisions by keyword"""
    try:
        decisions = await DecisionService.search_decisions(session, query, limit, skip)
        return {
            "query": query,
            "total": len(decisions),
            "results": [DecisionResponse.model_validate(d).model_dump() for d in decisions],
        }
    except Exception as e:
        logger.error(f"Error searching decisions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/decisions/{decision_id}/assumptions-health", tags=["Decisions"])
async def get_assumptions_health(decision_id: UUID, session: AsyncSession = Depends(get_db)):
    """Get health status of all assumptions for a decision"""
    try:
        health = await DecisionService.check_assumptions_status(session, decision_id)
        return {"decision_id": decision_id, "assumptions_health": health}
    except Exception as e:
        logger.error(f"Error checking assumptions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


# ============================================================================
# AI Endpoints
# ============================================================================

@app.post("/api/ai/extract-decision", response_model=AIExtractionResponse, tags=["AI"])
async def extract_decision(extraction_request: AIExtractionRequest):
    """Extract decision from unstructured text using AI"""
    try:
        result = await extract_decision_from_context(
            extraction_request.context, extraction_request.hint
        )
        return result
    except Exception as e:
        logger.error(f"Error extracting decision: {e}")
        raise HTTPException(status_code=500, detail="Failed to extract decision")


@app.post("/api/ai/extract-and-create-decision", response_model=DecisionResponse, tags=["AI"])
async def extract_and_create_decision(
    extraction_request: AIExtractionRequest,
    user_id: UUID = Query(...),
    session: AsyncSession = Depends(get_db),
):
    """Extract decision from text and immediately create it"""
    try:
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        extracted = await extract_decision_from_context(
            extraction_request.context, extraction_request.hint
        )

        # Convert to DecisionCreate
        decision_create = DecisionCreate(
            title=extracted.title,
            context=extraction_request.context,
            chosen_option=extracted.chosen_option,
            rejected_options=extracted.rejected_options,
            confidence=extracted.confidence,
            assumptions=extracted.assumptions,
        )

        decision = await DecisionService.create_decision(session, user, decision_create)
        return DecisionResponse.model_validate(decision)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in extraction and creation: {e}")
        raise HTTPException(status_code=500, detail="Failed to process decision")


# ============================================================================
# Root
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": "Decision Memory OS API",
        "version": "1.0.0",
        "description": "Event-sourced decision capture and reasoning system",
        "docs": "/docs",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.ENVIRONMENT == "development",
    )
