"""
Simple notifications consumer.

Listens to order events from RabbitMQ and, for now, just prints them.
You can extend `handle_event` to send emails, push notifications, etc.
"""

import asyncio
import json
from typing import Any, Dict

import aio_pika
from aio_pika import ExchangeType

RABBIT_URL = "amqp://guest:guest@localhost/"
EXCHANGE_NAME = "orders"
QUEUE_NAME = "order_notifications"
ROUTING_KEY = "order.*"


async def handle_event(event: Dict[str, Any]) -> None:
    """
    Handle a single event payload.

    For now we just print it; here you can call `send_email`, etc.
    """
    print("📦 New event:", event)


async def main() -> None:
    connection = await aio_pika.connect_robust(RABBIT_URL)
    channel = await connection.channel()

    exchange = await channel.declare_exchange(
        EXCHANGE_NAME,
        ExchangeType.TOPIC,
        durable=True,
    )

    queue = await channel.declare_queue(QUEUE_NAME, durable=True)
    await queue.bind(exchange, ROUTING_KEY)

    async with queue.iterator() as queue_iter:
        async for message in queue_iter:
            async with message.process():
                data = json.loads(message.body)
                await handle_event(data)


if __name__ == "__main__":
    asyncio.run(main())
