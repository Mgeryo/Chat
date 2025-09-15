import asyncio
import logging
import sys

from app.config import settings
from aiogram import Bot, Dispatcher
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
import aio_pika

TOKEN = settings.TOKEN
CHAT_ID = settings.CHAT_ID

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Фиксированная клавиатура внизу чата
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📩 Считать последние 10 сообщений")]
    ],
    resize_keyboard=True  # Кнопка адаптируется под размер экрана
)

# функция для чтения последних N сообщений из очереди
async def read_last_messages(queue_name="orders", n=10):
    connection = await aio_pika.connect_robust(
        f"amqp://guest:guest@{settings.RABBITMQ_HOST}:{settings.RABBITMQ_PORT}/"
    )
    messages = []

    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue(queue_name, durable=True)

        try:
            async for message in queue.iterator(timeout=1):
                async with message.process():
                    messages.append(message.body.decode())
                    if len(messages) > n:
                        messages.pop(0)
        except asyncio.TimeoutError:
            pass

    return messages

# обработка текстового сообщения с кнопки
@dp.message()
async def handle_text(message: Message):
    if message.text == "📩 Считать последние 10 сообщений":
        last_messages = await read_last_messages(n=10)
        if last_messages:
            for msg in last_messages:
                await message.answer(msg)
        else:
            await message.answer("Сообщений нет")

# кнопка при старте бота
async def send_initial_keyboard():
    chat_id = CHAT_ID  
    await bot.send_message(
        chat_id=chat_id,
        text="Можете считать сообщения",
        reply_markup=keyboard
    )

async def main():
    logging.info("Бот стартует")
    await send_initial_keyboard()
    await dp.start_polling(bot)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
