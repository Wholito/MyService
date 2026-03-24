"""
Domain helpers for order-related events.

Right now we only provide helpers to build outbox records.
Publishing to RabbitMQ is handled by `app.workers.outbox_worker`.
"""

from app.models.outbox import OutboxEvent


def build_order_created_event(order_id: int, status: str) -> OutboxEvent:
    """
    Create an `OutboxEvent` instance for an "order.created" event.
    """
    return OutboxEvent(
        event_type="order.created",
        payload={
            "order_id": order_id,
            "status": status,
        },
    )


def build_order_updated_event(order_id: int, status: str) -> OutboxEvent:
    return OutboxEvent(
        event_type="order.updated",
        payload={
            "order_id": order_id,
            "status": status,
        },
    )
