import logging
from datetime import datetime, timezone, timedelta
from typing import Optional, List
from uuid import UUID
from sqlalchemy import select, and_, or_, desc
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession
from models import (
    Decision, DecisionEvent, User, Assumption, AuditLog,
    DecisionStatus, EventType, AssumptionStatus,
)
from schemas import (
    DecisionCreate, DecisionUpdate, DecisionResponse, 
    DecisionDetailResponse, DecisionListResponse,
)

logger = logging.getLogger(__name__)


class DecisionService:
    """Service for decision CRUD operations and business logic"""

    @staticmethod
    async def create_decision(
        session: AsyncSession,
        user: User,
        decision_data: DecisionCreate,
    ) -> Decision:
        """Create a new decision with initial event"""
        try:
            # Create decision
            decision = Decision(
                title=decision_data.title,
                context=decision_data.context,
                chosen_option=decision_data.chosen_option.model_dump(),
                rejected_options=[opt.model_dump() for opt in decision_data.rejected_options],
                owner_id=user.id,
                confidence=decision_data.confidence,
                tags=decision_data.tags,
                linked_artifacts=decision_data.linked_artifacts,
                status=DecisionStatus.ACTIVE.value,
            )

            # Create assumptions
            for assumption_data in decision_data.assumptions:
                assumption = Assumption(
                    decision=decision,
                    statement=assumption_data.statement,
                    conditions=assumption_data.conditions,
                    valid_until=assumption_data.valid_until,
                    watchers=[w.model_dump() for w in assumption_data.watchers],
                    status=AssumptionStatus.VALID.value,
                )
                decision.assumptions.append(assumption)

            # Create creation event
            creation_event = DecisionEvent(
                decision=decision,
                actor_id=user.id,
                event_type=EventType.CREATED.value,
                payload={
                    "title": decision.title,
                    "context": decision.context,
                    "chosen_option": decision.chosen_option,
                },
            )
            decision.events.append(creation_event)

            session.add(decision)
            await session.commit()
            await session.refresh(decision, ["owner", "assumptions", "events"])

            # Log audit
            await DecisionService._audit_log(
                session, user.id, "CREATE", "Decision", decision.id, {"title": decision.title}
            )

            return decision

        except Exception as e:
            logger.error(f"Error creating decision: {e}")
            await session.rollback()
            raise

    @staticmethod
    async def get_decision(
        session: AsyncSession,
        decision_id: UUID,
        include_events: bool = False,
    ) -> Optional[Decision]:
        """Get a decision by ID"""
        query = (
            select(Decision)
            .where(Decision.id == decision_id)
            .options(joinedload(Decision.owner), joinedload(Decision.assumptions))
        )

        if include_events:
            query = query.options(joinedload(Decision.events))

        result = await session.execute(query)
        return result.unique().scalar_one_or_none()

    @staticmethod
    async def list_decisions(
        session: AsyncSession,
        user_id: Optional[UUID] = None,
        status: Optional[List[DecisionStatus]] = None,
        tags: Optional[List[str]] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> DecisionListResponse:
        """List decisions with filtering"""
        query = select(Decision).options(
            joinedload(Decision.owner),
            joinedload(Decision.assumptions),
        )

        # Apply filters
        filters = []
        if user_id:
            filters.append(Decision.owner_id == user_id)
        if status:
            filters.append(Decision.status.in_([s.value for s in status]))
        if tags:
            filters.append(Decision.tags.contains(tags))

        if filters:
            query = query.where(and_(*filters))

        # Get total count
        from sqlalchemy import func
        count_query = select(func.count()).select_from(Decision)
        if filters:
            count_query = count_query.where(and_(*filters))
        count_result = await session.execute(count_query)
        total = count_result.scalar() or 0

        # Apply pagination and ordering
        query = query.order_by(desc(Decision.created_at)).offset(skip).limit(limit)

        result = await session.execute(query)
        decisions = result.unique().scalars().all()

        return DecisionListResponse(
            total=total,
            items=[DecisionResponse.model_validate(d) for d in decisions],
        )

    @staticmethod
    async def update_decision(
        session: AsyncSession,
        decision_id: UUID,
        user: User,
        update_data: DecisionUpdate,
    ) -> Decision:
        """Update a decision and record event"""
        try:
            decision = await DecisionService.get_decision(session, decision_id)
            if not decision:
                raise ValueError(f"Decision {decision_id} not found")

            # Track changes
            changes = {}

            # Update fields
            if update_data.title is not None:
                changes["title"] = {"old": decision.title, "new": update_data.title}
                decision.title = update_data.title

            if update_data.context is not None:
                changes["context"] = {"old": decision.context[:100], "new": update_data.context[:100]}
                decision.context = update_data.context

            if update_data.chosen_option is not None:
                changes["chosen_option"] = "Updated"
                decision.chosen_option = update_data.chosen_option.model_dump()

            if update_data.rejected_options is not None:
                changes["rejected_options"] = f"Updated to {len(update_data.rejected_options)} options"
                decision.rejected_options = [opt.model_dump() for opt in update_data.rejected_options]

            if update_data.confidence is not None:
                changes["confidence"] = {"old": float(decision.confidence), "new": update_data.confidence}
                decision.confidence = update_data.confidence

            if update_data.status is not None:
                changes["status"] = {"old": decision.status, "new": update_data.status.value}
                decision.status = update_data.status.value

            if update_data.tags is not None:
                changes["tags"] = {"old": decision.tags, "new": update_data.tags}
                decision.tags = update_data.tags

            # Create update event
            if changes:
                update_event = DecisionEvent(
                    decision=decision,
                    actor_id=user.id,
                    event_type=EventType.UPDATED.value,
                    payload=changes,
                )
                decision.events.append(update_event)

            session.add(decision)
            await session.commit()
            await session.refresh(decision, ["owner", "assumptions", "events"])

            await DecisionService._audit_log(
                session, user.id, "UPDATE", "Decision", decision.id, changes
            )

            return decision

        except Exception as e:
            logger.error(f"Error updating decision: {e}")
            await session.rollback()
            raise

    @staticmethod
    async def invalidate_decision(
        session: AsyncSession,
        decision_id: UUID,
        user: User,
        reason: str = "",
    ) -> Decision:
        """Mark a decision as invalidated"""
        try:
            decision = await DecisionService.get_decision(session, decision_id)
            if not decision:
                raise ValueError(f"Decision {decision_id} not found")

            decision.status = DecisionStatus.INVALIDATED.value

            # Create invalidation event
            invalidation_event = DecisionEvent(
                decision=decision,
                actor_id=user.id,
                event_type=EventType.INVALIDATED.value,
                payload={"reason": reason},
            )
            decision.events.append(invalidation_event)

            session.add(decision)
            await session.commit()
            await session.refresh(decision, ["owner", "assumptions", "events"])

            await DecisionService._audit_log(
                session, user.id, "INVALIDATE", "Decision", decision.id, {"reason": reason}
            )

            return decision

        except Exception as e:
            logger.error(f"Error invalidating decision: {e}")
            await session.rollback()
            raise

    @staticmethod
    async def get_decision_at_time(
        session: AsyncSession,
        decision_id: UUID,
        at_time: datetime,
    ) -> Optional[dict]:
        """
        Temporal query: Get decision state at a specific point in time.
        Returns the decision data based on events up to that timestamp.
        """
        # Get all events up to the specified time
        query = (
            select(DecisionEvent)
            .where(
                and_(
                    DecisionEvent.decision_id == decision_id,
                    DecisionEvent.timestamp <= at_time,
                )
            )
            .order_by(DecisionEvent.timestamp)
        )

        result = await session.execute(query)
        events = result.scalars().all()

        if not events:
            return None

        # Reconstruct decision state from events
        decision_state = {
            "title": None,
            "context": None,
            "chosen_option": None,
            "status": DecisionStatus.ACTIVE.value,
            "created_at": None,
        }

        for event in events:
            if event.event_type == EventType.CREATED.value:
                decision_state.update(event.payload)
                decision_state["created_at"] = event.timestamp
            elif event.event_type == EventType.UPDATED.value:
                for key, change in event.payload.items():
                    if isinstance(change, dict) and "new" in change:
                        decision_state[key] = change["new"]
            elif event.event_type == EventType.INVALIDATED.value:
                decision_state["status"] = DecisionStatus.INVALIDATED.value

        return decision_state

    @staticmethod
    async def search_decisions(
        session: AsyncSession,
        query: str,
        limit: int = 10,
        skip: int = 0,
    ) -> List[Decision]:
        """Search decisions by title or context (simple keyword search)"""
        search_query = f"%{query}%"
        stmt = (
            select(Decision)
            .where(
                or_(
                    Decision.title.ilike(search_query),
                    Decision.context.ilike(search_query),
                )
            )
            .options(joinedload(Decision.owner), joinedload(Decision.assumptions))
            .order_by(desc(Decision.created_at))
            .offset(skip)
            .limit(limit)
        )

        result = await session.execute(stmt)
        return result.unique().scalars().all()

    @staticmethod
    async def check_assumptions_status(
        session: AsyncSession,
        decision_id: UUID,
    ) -> dict:
        """
        Check which assumptions are valid, broken, or unknown.
        Returns summary of assumption health.
        """
        decision = await DecisionService.get_decision(session, decision_id)
        if not decision:
            raise ValueError(f"Decision {decision_id} not found")

        summary = {
            "total": len(decision.assumptions),
            "valid": 0,
            "broken": 0,
            "unknown": 0,
        }

        now = datetime.now(timezone.utc)

        for assumption in decision.assumptions:
            # Check if assumption has expired
            if assumption.valid_until and assumption.valid_until < now:
                if assumption.status != AssumptionStatus.BROKEN.value:
                    assumption.status = AssumptionStatus.BROKEN.value
                    session.add(assumption)

            if assumption.status == AssumptionStatus.VALID.value:
                summary["valid"] += 1
            elif assumption.status == AssumptionStatus.BROKEN.value:
                summary["broken"] += 1
            else:
                summary["unknown"] += 1

        await session.commit()
        return summary

    @staticmethod
    async def _audit_log(
        session: AsyncSession,
        user_id: Optional[UUID],
        action: str,
        resource_type: str,
        resource_id: UUID,
        details: dict,
    ):
        """Record an audit log entry"""
        try:
            log = AuditLog(
                user_id=user_id,
                action=action,
                resource_type=resource_type,
                resource_id=resource_id,
                details=details,
            )
            session.add(log)
            await session.commit()
        except Exception as e:
            logger.error(f"Error creating audit log: {e}")
