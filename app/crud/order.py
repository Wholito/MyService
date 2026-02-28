from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.order import Order
from app.schemas.order import OrderCreate

async def create_order(db: AsyncSession, data: OrderCreate) -> Order:
    order = Order(**data.dict())
    db.add(order)
    await db.commit()
    await db.refresh(order)
    return order

async def get_orders(db: AsyncSession):
    result = await db.execute(select(Order))
    return result.scalars().all()

async def get_order(db: AsyncSession, order_id: int):
    result = await db.execute(
        select(Order).where(Order.id == order_id)
    )
    return result.scalar_one_or_none()
