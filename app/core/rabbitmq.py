import os
import json
import aio_pika
from aio_pika import ExchangeType, Message, DeliveryMode

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost/")

EXCHANGE_NAME = "orders"
EXCHANGE_TYPE = ExchangeType.TOPIC

_connection: aio_pika.RobustConnection | None = None
_channel: aio_pika.RobustChannel | None = None
_exchange: aio_pika.Exchange | None = None


# ---------------------------
# Connection lifecycle
# ---------------------------

async def connect():
    global _connection, _channel, _exchange

    if _connection:
        return _exchange

    _connection = await aio_pika.connect_robust(RABBITMQ_URL)
    _channel = await _connection.channel()

    _exchange = await _channel.declare_exchange(
        EXCHANGE_NAME,
        EXCHANGE_TYPE,
        durable=True,
    )

    return _exchange


async def close():
    global _connection, _channel, _exchange

    if _channel:
        await _channel.close()

    if _connection:
        await _connection.close()

    _connection = None
    _channel = None
    _exchange = None


# ---------------------------
# FastAPI lifecycle helpers
# ---------------------------

async def init_rabbit():
    """
    Helper for FastAPI startup hook.
    Establishes connection and declares exchange.
    """
    await connect()


async def close_rabbit():
    """
    Helper for FastAPI shutdown hook.
    Closes connection and cleans up globals.
    """
    await close()


# ---------------------------
# Publishing
# ---------------------------

async def publish_event(event_type: str, payload: dict):
    exchange = await connect()

    body = json.dumps(
        {
            "type": event_type,
            "payload": payload,
        }
    ).encode("utf-8")

    message = Message(
        body=body,
        content_type="application/json",
        delivery_mode=DeliveryMode.PERSISTENT,
    )

    await exchange.publish(
        message,
        routing_key=event_type,
    )
