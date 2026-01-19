from datetime import datetime, timezone
from typing import Optional, List
from enum import Enum
from uuid import uuid4
from sqlalchemy import (
    Column, String, DateTime, Numeric, Text, JSON, 
    ForeignKey, Table, Index, func, ARRAY, TypeDecorator
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
import uuid as uuid_lib

from database import Base


# Enums
class DecisionStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INVALIDATED = "INVALIDATED"
    SUPERSEDED = "SUPERSEDED"


class EventType(str, Enum):
    CREATED = "CREATED"
    UPDATED = "UPDATED"
    INVALIDATED = "INVALIDATED"
    REVIEWED = "REVIEWED"


class AssumptionStatus(str, Enum):
    VALID = "VALID"
    BROKEN = "BROKEN"
    UNKNOWN = "UNKNOWN"


class WatcherType(str, Enum):
    METRIC = "METRIC"
    DATE = "DATE"
    EVENT = "EVENT"
    MANUAL = "MANUAL"


# Models
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid_lib.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    avatar_url = Column(String(512), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    decisions = relationship("Decision", back_populates="owner", foreign_keys="Decision.owner_id")
    events = relationship("DecisionEvent", back_populates="actor")


class Decision(Base):
    __tablename__ = "decisions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid_lib.uuid4)
    title = Column(String(255), nullable=False)
    context = Column(Text, nullable=False)
    chosen_option = Column(JSON, nullable=False)  # Option object as JSON
    rejected_options = Column(JSON, nullable=False, default=list)  # List of Option objects
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    confidence = Column(Numeric(precision=3, scale=2), nullable=False, default=0.5)
    status = Column(String(50), nullable=False, default=DecisionStatus.ACTIVE.value)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    review_at = Column(DateTime(timezone=True), nullable=True)
    tags = Column(ARRAY(String), nullable=False, default=list)
    linked_artifacts = Column(JSON, nullable=False, default=list)

    owner = relationship("User", back_populates="decisions", foreign_keys=[owner_id])
    assumptions = relationship("Assumption", back_populates="decision", cascade="all, delete-orphan")
    events = relationship("DecisionEvent", back_populates="decision", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_decisions_owner_created", "owner_id", "created_at"),
        Index("ix_decisions_status_created", "status", "created_at"),
    )


class Assumption(Base):
    __tablename__ = "assumptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid_lib.uuid4)
    decision_id = Column(UUID(as_uuid=True), ForeignKey("decisions.id"), nullable=False, index=True)
    statement = Column(Text, nullable=False)
    conditions = Column(JSON, nullable=False, default=dict)
    valid_until = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(50), nullable=False, default=AssumptionStatus.VALID.value)
    watchers = Column(JSON, nullable=False, default=list)  # List of WatcherConfig objects
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    decision = relationship("Decision", back_populates="assumptions")


class DecisionEvent(Base):
    __tablename__ = "decision_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid_lib.uuid4)
    decision_id = Column(UUID(as_uuid=True), ForeignKey("decisions.id"), nullable=False, index=True)
    actor_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    event_type = Column(String(50), nullable=False)
    payload = Column(JSON, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    decision = relationship("Decision", back_populates="events")
    actor = relationship("User", back_populates="events")

    __table_args__ = (
        Index("ix_decision_events_decision_timestamp", "decision_id", "timestamp"),
    )


class VectorEmbedding(Base):
    __tablename__ = "vector_embeddings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid_lib.uuid4)
    decision_id = Column(UUID(as_uuid=True), ForeignKey("decisions.id"), nullable=False, unique=True, index=True)
    embedding = Column(String, nullable=False)  # pgvector format
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid_lib.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    action = Column(String(255), nullable=False)
    resource_type = Column(String(100), nullable=False)
    resource_id = Column(UUID(as_uuid=True), nullable=False)
    details = Column(JSON, nullable=False, default=dict)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    __table_args__ = (
        Index("ix_audit_logs_resource", "resource_type", "resource_id"),
        Index("ix_audit_logs_user_timestamp", "user_id", "timestamp"),
    )
