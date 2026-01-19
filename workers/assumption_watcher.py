import asyncio
import logging
from datetime import datetime, timezone
from uuid import UUID
import httpx
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from models import Assumption, Decision, AssumptionStatus, DecisionEvent, EventType, User
from config import settings

logger = logging.getLogger(__name__)
logging.basicConfig(level=settings.LOG_LEVEL)

# Database setup
engine = create_async_engine(
    settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"),
    echo=False,
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class AssumptionWatcher:
    """
    Background worker that monitors assumptions and triggers alerts
    when assumptions break.
    """

    def __init__(self):
        self.session_maker = async_session_maker
        self.http_client = httpx.AsyncClient()

    async def run(self, check_interval: int = 300):
        """
        Main loop for assumption monitoring.
        Runs every check_interval seconds (default 5 minutes).
        """
        logger.info("Starting Assumption Watcher...")

        while True:
            try:
                await self.check_all_assumptions()
                logger.info(f"Sleeping for {check_interval} seconds...")
                await asyncio.sleep(check_interval)
            except Exception as e:
                logger.error(f"Error in watcher loop: {e}")
                await asyncio.sleep(check_interval)

    async def check_all_assumptions(self):
        """Check all active assumptions"""
        async with self.session_maker() as session:
            try:
                # Get all valid assumptions
                query = select(Assumption).where(Assumption.status == AssumptionStatus.VALID.value)
                result = await session.execute(query)
                assumptions = result.scalars().all()

                logger.info(f"Checking {len(assumptions)} assumptions...")

                for assumption in assumptions:
                    await self.check_assumption(session, assumption)

                await session.commit()
            except Exception as e:
                logger.error(f"Error checking assumptions: {e}")
                await session.rollback()

    async def check_assumption(self, session: AsyncSession, assumption: Assumption):
        """Check a single assumption and break it if conditions are met"""
        try:
            # Check date-based watchers
            if assumption.valid_until and assumption.valid_until < datetime.now(timezone.utc):
                await self._break_assumption(session, assumption, "Expiration date reached")
                return

            # Check metric and event watchers
            for watcher in assumption.watchers:
                watcher_type = watcher.get("type")

                if watcher_type == "METRIC":
                    await self._check_metric_watcher(session, assumption, watcher)
                elif watcher_type == "EVENT":
                    await self._check_event_watcher(session, assumption, watcher)
                elif watcher_type == "DATE":
                    await self._check_date_watcher(session, assumption, watcher)

        except Exception as e:
            logger.error(f"Error checking assumption {assumption.id}: {e}")

    async def _check_metric_watcher(self, session: AsyncSession, assumption: Assumption, watcher: dict):
        """Check metric-based watcher"""
        try:
            metric_id = watcher.get("metric_id")
            threshold = watcher.get("threshold")

            if not metric_id or threshold is None:
                logger.warning(f"Invalid metric watcher: {watcher}")
                return

            # In a real implementation, this would fetch from Datadog, Grafana, etc.
            # For now, we'll simulate a webhook-based metric check
            current_value = await self._fetch_metric(metric_id)

            if current_value is not None and current_value > threshold:
                await self._break_assumption(
                    session, assumption, f"Metric {metric_id} exceeded threshold: {current_value} > {threshold}"
                )
        except Exception as e:
            logger.error(f"Error checking metric watcher: {e}")

    async def _check_event_watcher(self, session: AsyncSession, assumption: Assumption, watcher: dict):
        """Check event-based watcher"""
        try:
            # This would check for specific events in the system
            # For example: "alert if customer churn > 5%"
            # Implementation depends on event system integration
            pass
        except Exception as e:
            logger.error(f"Error checking event watcher: {e}")

    async def _check_date_watcher(self, session: AsyncSession, assumption: Assumption, watcher: dict):
        """Check date-based watcher"""
        try:
            check_date = watcher.get("check_date")
            if check_date and datetime.fromisoformat(check_date) < datetime.now(timezone.utc):
                await self._break_assumption(session, assumption, f"Check date {check_date} passed")
        except Exception as e:
            logger.error(f"Error checking date watcher: {e}")

    async def _fetch_metric(self, metric_id: str) -> float | None:
        """
        Fetch metric value from external source.
        In production, this would integrate with Datadog, Grafana, Prometheus, etc.
        """
        try:
            # Example: fetch from a webhook endpoint
            # This is a placeholder implementation
            logger.info(f"Fetching metric {metric_id}...")
            # Simulate metric fetch
            return None
        except Exception as e:
            logger.error(f"Error fetching metric {metric_id}: {e}")
            return None

    async def _break_assumption(self, session: AsyncSession, assumption: Assumption, reason: str):
        """Mark assumption as broken and create alert"""
        try:
            logger.warning(f"Breaking assumption {assumption.id}: {reason}")

            # Update assumption status
            assumption.status = AssumptionStatus.BROKEN.value
            session.add(assumption)

            # Get decision for context
            decision = await session.execute(
                select(Decision).where(Decision.id == assumption.decision_id)
            )
            decision = decision.scalar_one_or_none()

            if decision:
                # Create event for the decision
                # Use system user (find or create)
                system_user = await self._get_or_create_system_user(session)

                event = DecisionEvent(
                    decision_id=decision.id,
                    actor_id=system_user.id,
                    event_type=EventType.UPDATED.value,
                    payload={
                        "assumption_broken": {
                            "assumption_id": str(assumption.id),
                            "statement": assumption.statement,
                            "reason": reason,
                        }
                    },
                )
                session.add(event)

                # Trigger alert (in production, send Slack, email, etc.)
                await self._trigger_alert(decision, assumption, reason)

            await session.commit()

        except Exception as e:
            logger.error(f"Error breaking assumption: {e}")
            await session.rollback()

    async def _get_or_create_system_user(self, session: AsyncSession) -> User:
        """Get or create a system user for automated events"""
        try:
            result = await session.execute(
                select(User).where(User.email == "system@decision-memory.local")
            )
            user = result.scalar_one_or_none()

            if not user:
                user = User(
                    email="system@decision-memory.local",
                    name="System",
                    avatar_url=None,
                )
                session.add(user)
                await session.flush()

            return user
        except Exception as e:
            logger.error(f"Error getting system user: {e}")
            raise

    async def _trigger_alert(self, decision: Decision, assumption: Assumption, reason: str):
        """
        Trigger alert for broken assumption.
        In production, integrate with:
        - Slack webhooks
        - Email notifications
        - PagerDuty
        - Custom webhook endpoints
        """
        try:
            alert_message = f"""
⚠️ **Assumption Broken in Decision**

**Decision**: {decision.title}
**Assumption**: {assumption.statement}
**Reason**: {reason}
**Decision Owner**: {decision.owner.email if decision.owner else 'Unknown'}

Review this decision: `/decisions/{decision.id}`
            """

            logger.warning(f"Alert: {alert_message}")

            # TODO: Send to Slack, email, webhooks, etc.
            # Example Slack webhook call:
            # await self.http_client.post(
            #     slack_webhook_url,
            #     json={"text": alert_message}
            # )

        except Exception as e:
            logger.error(f"Error triggering alert: {e}")


async def main():
    """Main entry point"""
    watcher = AssumptionWatcher()
    await watcher.run(check_interval=60)  # Check every minute during development


if __name__ == "__main__":
    asyncio.run(main())
