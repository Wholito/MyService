from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.deps import get_db
from app.core.cache import set_order_in_cache, get_order_from_cache
from app.core.logs import log_order_event
from app.models.order import Order
from app.schemas.order import OrderCreate, OrderRead, OrderUpdate
from app.services.order_events import build_order_created_event, build_order_updated_event


router = APIRouter(prefix="/orders", tags=["Orders"])

@router.post("/", response_model=OrderRead)
async def create_order(
    order_in: OrderCreate,
    session: AsyncSession = Depends(get_db),
):
    order = Order(**order_in.model_dump())
    session.add(order)
    await session.flush()

    # Create outbox event for reliable publishing to RabbitMQ
    outbox = build_order_created_event(order.id, order.status.value)
    session.add(outbox)

    await session.commit()
    await session.refresh(order)

    # Cache and log asynchronously (fire-and-forget)
    await set_order_in_cache(order)
    await log_order_event(
        "order.created",
        {
            "order_id": order.id,
            "status": order.status.value,
        },
    )

    return order

@router.get("/", response_model=list[OrderRead])
async def list_orders(
    session: AsyncSession = Depends(get_db),
):
    result = await session.execute(select(Order))
    return result.scalars().all()


@router.get("/{order_id}", response_model=OrderRead)
async def get_order(
    order_id: int,
    session: AsyncSession = Depends(get_db),
):
    # Try cache first
    cached = await get_order_from_cache(order_id)
    if cached:
        return cached

    result = await session.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return order


@router.patch("/{order_id}", response_model=OrderRead)
async def update_order(
    order_id: int,
    order_in: OrderUpdate,
    session: AsyncSession = Depends(get_db),
):
    result = await session.execute(select(Order).where(Order.id == order_id))
    order = result.scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    changes = order_in.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(order, field, value)

    outbox = build_order_updated_event(order.id, order.status.value)
    session.add(outbox)
    await session.commit()
    await session.refresh(order)

    await set_order_in_cache(order)
    await log_order_event(
        "order.updated",
        {
            "order_id": order.id,
            "status": order.status.value,
        },
    )

    return order
