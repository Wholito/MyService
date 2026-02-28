"""
One-off script to publish all pending outbox events.

In normal operation you should run the dedicated
`app.workers.outbox_worker` (configured in `docker-compose.yml`).
This module can still be useful for manual runs / debugging.
"""

import asyncio
from sqlalchemy import select

from app.models.outbox import OutboxEvent
from app.core.database import AsyncSessionLocal
from app.core.rabbitmq import publish_event, connect, close


async def publish_outbox_events_once() -> int:
    """
    Publish all unprocessed outbox events in a single batch.

    Returns number of events published.
    """
    await connect()

    published = 0
    async with AsyncSessionLocal() as session:
        async with session.begin():
            result = await session.execute(
                select(OutboxEvent).where(OutboxEvent.processed == False)
            )

            for event in result.scalars():
                await publish_event(event.event_type, event.payload)
                event.processed = True
                published += 1

    await close()
    return published


if __name__ == "__main__":
    count = asyncio.run(publish_outbox_events_once())
    print(f"Published {count} outbox events")
