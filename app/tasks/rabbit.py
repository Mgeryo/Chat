from faststream.rabbit.fastapi import RabbitRouter
from app.config import settings

# создаем приложение rabbit
router = RabbitRouter(f"amqp://{settings.RABBITMQ_HOST}:{settings.RABBITMQ_PORT}")

@router.post("/order")
async def add_message_to_queue(data: str):
    await router.broker.publish(
        message=data,
        queue="orders",
    )