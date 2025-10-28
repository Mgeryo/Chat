#!/bin/bash
set -e

# Ждём сервисы
dockerize -wait tcp://db:5432 -timeout 60s
dockerize -wait tcp://redis:6379 -timeout 60s
dockerize -wait tcp://rabbitmq:5672 -timeout 90s

echo "RabbitMQ готов, запускаем бот..."
sleep 5

# Запуск бота 
exec python -m app.tgbot.bot