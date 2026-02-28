from fastapi import FastAPI
from app.routers.orders import router as orders_router
from app.core.rabbitmq import init_rabbit, close_rabbit

app = FastAPI()

app.include_router(orders_router, prefix="/orders", tags=["Orders"])


@app.on_event("startup")
async def startup():
    await init_rabbit()


@app.on_event("shutdown")
async def shutdown():
    await close_rabbit()
