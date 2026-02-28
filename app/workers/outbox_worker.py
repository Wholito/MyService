import asyncio
from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.outbox import OutboxEvent
from app.core.rabbitmq import connect, publish_event, close


async def process_outbox():
    await connect()

    try:
        while True:
            async with AsyncSessionLocal() as session:
                async with session.begin():
                    stmt = (
                        select(OutboxEvent)
                        .where(OutboxEvent.processed == False)
                        .order_by(OutboxEvent.id)
                        .limit(10)
                        .with_for_update(skip_locked=True)
                    )

                    result = await session.execute(stmt)
                    events = result.scalars().all()

                    if not events:
                        await asyncio.sleep(1)
                        continue

                    for event in events:
                        # Publish to RabbitMQ using event_type as routing key
                        await publish_event(event.event_type, event.payload)
                        event.processed = True

    except asyncio.CancelledError:
        pass
    finally:
        await close()


if __name__ == "__main__":
    asyncio.run(process_outbox())
