from datetime import datetime
from typing import Optional, List
from enum import Enum
from pydantic import BaseModel, Field
from uuid import UUID


# Enums
class DecisionStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INVALIDATED = "INVALIDATED"
    SUPERSEDED = "SUPERSEDED"


class AssumptionStatus(str, Enum):
    VALID = "VALID"
    BROKEN = "BROKEN"
    UNKNOWN = "UNKNOWN"


class WatcherType(str, Enum):
    METRIC = "METRIC"
    DATE = "DATE"
    EVENT = "EVENT"
    MANUAL = "MANUAL"


# Schemas
class UserBase(BaseModel):
    email: str
    name: str
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class OptionSchema(BaseModel):
    description: str
    pros: List[str] = []
    cons: List[str] = []
    reasoning: Optional[str] = None


class WatcherConfigSchema(BaseModel):
    type: WatcherType
    threshold: Optional[float] = None
    metric_id: Optional[str] = None
    check_interval: Optional[str] = None


class AssumptionCreate(BaseModel):
    statement: str
    conditions: dict = {}
    valid_until: Optional[datetime] = None
    watchers: List[WatcherConfigSchema] = []


class AssumptionUpdate(BaseModel):
    statement: Optional[str] = None
    status: Optional[AssumptionStatus] = None
    valid_until: Optional[datetime] = None
    watchers: Optional[List[WatcherConfigSchema]] = None


class AssumptionResponse(BaseModel):
    id: UUID
    statement: str
    conditions: dict
    valid_until: Optional[datetime]
    status: AssumptionStatus
    watchers: List[WatcherConfigSchema]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DecisionCreate(BaseModel):
    title: str
    context: str
    chosen_option: OptionSchema
    rejected_options: List[OptionSchema] = []
    confidence: float = Field(0.5, ge=0, le=1)
    tags: List[str] = []
    linked_artifacts: List[dict] = []
    assumptions: List[AssumptionCreate] = []


class DecisionUpdate(BaseModel):
    title: Optional[str] = None
    context: Optional[str] = None
    chosen_option: Optional[OptionSchema] = None
    rejected_options: Optional[List[OptionSchema]] = None
    confidence: Optional[float] = Field(None, ge=0, le=1)
    status: Optional[DecisionStatus] = None
    tags: Optional[List[str]] = None
    linked_artifacts: Optional[List[dict]] = None


class DecisionEventResponse(BaseModel):
    id: UUID
    event_type: str
    actor: UserResponse
    timestamp: datetime
    payload: dict

    class Config:
        from_attributes = True


class DecisionResponse(BaseModel):
    id: UUID
    title: str
    context: str
    chosen_option: dict
    rejected_options: List[dict]
    confidence: float
    status: DecisionStatus
    created_at: datetime
    review_at: Optional[datetime]
    tags: List[str]
    linked_artifacts: List[dict]
    owner: UserResponse
    assumptions: List[AssumptionResponse]

    class Config:
        from_attributes = True


class DecisionDetailResponse(DecisionResponse):
    events: List[DecisionEventResponse]


class DecisionListResponse(BaseModel):
    total: int
    items: List[DecisionResponse]


class AIExtractionRequest(BaseModel):
    context: str = Field(..., description="Text or conversation to extract decision from")
    hint: Optional[str] = None


class AIExtractionResponse(BaseModel):
    title: str
    chosen_option: OptionSchema
    rejected_options: List[OptionSchema]
    assumptions: List[AssumptionCreate]
    confidence: float
    reasoning: Optional[str]


class SearchQuery(BaseModel):
    query: str
    limit: int = 10
    offset: int = 0
    tags: Optional[List[str]] = None
    status: Optional[List[DecisionStatus]] = None


class DecisionRecommendation(BaseModel):
    decision_id: UUID
    title: str
    similarity_score: float
    reason: str


class DecisionTimelineItem(BaseModel):
    id: UUID
    title: str
    created_at: datetime
    status: DecisionStatus
    confidence: float


class TimelineResponse(BaseModel):
    items: List[DecisionTimelineItem]
