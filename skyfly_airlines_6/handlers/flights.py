import datetime

from skyfly_airlines_6.config import bot
from skyfly_airlines_6.db.init_db import redis_client
from skyfly_airlines_6.handlers.dto import class_map
from skyfly_airlines_6.services.flight_info import search_flights


@bot.message_handler(func=lambda message: message.text == '✈ Поиск билетов')
async def handle_search(message):
    redis_client.set(f"search_step:{message.chat.id}", "city_from")
    await bot.send_message(chat_id=message.chat.id, text="Введите город отправления:")


@bot.message_handler(func=lambda msg: redis_client.get(f"search_step:{msg.chat.id}") == "city_from")
async def handle_city_from(message):
    redis_client.set(f"user:{message.chat.id}:city_from", message.text)
    redis_client.set(f"search_step:{message.chat.id}", "city_to")
    await bot.send_message(chat_id=message.chat.id, text="Введите город назначения:")


@bot.message_handler(func=lambda msg: redis_client.get(f"search_step:{msg.chat.id}") == "city_to")
async def handle_city_to(message):
    redis_client.set(f"user:{message.chat.id}:city_to", message.text)
    redis_client.set(f"search_step:{message.chat.id}", "departure_date")
    await bot.send_message(chat_id=message.chat.id, text="Введите дату вылета (в формате ГГГГ-ММ-ДД. 2025-05-17)")


@bot.message_handler(func=lambda msg: redis_client.get(f"search_step:{msg.chat.id}") == "departure_date")
async def handle_departure_date(message):
    redis_client.set(f"user:{message.chat.id}:departure_date", message.text)
    redis_client.set(f"search_step:{message.chat.id}", "arrival_date")
    await bot.send_message(
        chat_id=message.chat.id,
        text="Введите дату прилета (можно пропустить, введя '-'), в формате ГГГГ-ММ-ДД. 2025-05-17"
    )


@bot.message_handler(func=lambda msg: redis_client.get(f"search_step:{msg.chat.id}") == "arrival_date")
async def handle_arrival_date(message):
    step_context = ""
    if message.text != "-":
        step_context = message.text

    redis_client.set(f"user:{message.chat.id}:arrival_date", step_context)
    redis_client.set(f"search_step:{message.chat.id}", "seat_class")
    await bot.send_message(chat_id=message.chat.id, text="Выберите класс места (эконом/комфорт/бизнес)")


@bot.message_handler(func=lambda msg: redis_client.get(f"search_step:{msg.chat.id}") == "seat_class")
async def handle_seat_class(message):
    if not class_map.get(message.text):
        await bot.send_message(chat_id=message.chat.id, text="Доступные классы: эконом/комфорт/бизнес")
        return

    redis_client.set(f"user:{message.chat.id}:seat_class", message.text)
    redis_client.set(f"search_step:{message.chat.id}", "max_price")
    await bot.send_message(
        chat_id=message.chat.id,
        text="Укажите максимальную цену за билет (в рублях)"
    )


@bot.message_handler(func=lambda msg: redis_client.get(f"search_step:{msg.chat.id}") == "max_price")
async def handle_seat_class(message):
    redis_client.set(f"user:{message.chat.id}:max_price", message.text)

    city_from = redis_client.get(f"user:{message.chat.id}:city_from")
    city_to = redis_client.get(f"user:{message.chat.id}:city_to")
    departure_date = redis_client.get(f"user:{message.chat.id}:departure_date")
    arrival_date = redis_client.get(f"user:{message.chat.id}:arrival_date")
    seat_class = redis_client.get(f"user:{message.chat.id}:seat_class")
    max_price = redis_client.get(f"user:{message.chat.id}:max_price")

    flights = await search_flights(
        origin=city_from,
        destination=city_to,
        departure_time=datetime.datetime.strptime(departure_date, "%Y-%m-%d").date(),
        arrival_time=datetime.datetime.strptime(arrival_date, "%Y-%m-%d").date() if arrival_date else None,
        seat_class=class_map[seat_class],
        price=int(max_price)
    )
    if not flights:
        await bot.send_message(chat_id=message.chat.id, text="Рейсов не найдено")

    result_text = []
    for flight in flights:
        result_text.append(
            f"✈ Рейс {flight.flight_number}\n"
            f"{flight.origin} -> {flight.destination}\n"
            f"{flight.departure_time.strftime('%d.%m %H:%M')} -> {flight.arrival_time.strftime('%d.%m %H:%M')}\n"
            f"Класс {flight.seat_class.name}, Цена: {flight.price}₽"
        )

    await bot.send_message(chat_id=message.chat.id, text="\n---\n".join(result_text))
    clear_search_state(chat_id=message.chat.id)


def clear_search_state(chat_id):
    keys = [
        f"user:{chat_id}:city_from",
        f"user:{chat_id}:city_to",
        f"user:{chat_id}:departure_date",
        f"user:{chat_id}:arrival_date",
        f"user:{chat_id}:seat_class",
        f"user:{chat_id}:max_price",
        f"search_step:{chat_id}"
    ]
    redis_client.delete(*keys)


@bot.message_handler(func=lambda msg: redis_client.get(f"search_step:{msg.chat.id}") == "max_price")
async def handle_seat_class(message):
    redis_client.set(f"user:{message.chat.id}:max_price", message.text)

    city_from = redis_client.get(f"user:{message.chat.id}:city_from")
    city_to = redis_client.get(f"user:{message.chat.id}:city_to")
    departure_date = redis_client.get(f"user:{message.chat.id}:departure_date")
    arrival_date = redis_client.get(f"user:{message.chat.id}:arrival_date")
    seat_class = redis_client.get(f"user:{message.chat.id}:seat_class")
    max_price = redis_client.get(f"user:{message.chat.id}:max_price")

    flights = await search_flights(
        origin=city_from,
        destination=city_to,
        departure_time=datetime.datetime.strptime(departure_date, "%Y-%m-%d").date(),
        arrival_time=datetime.datetime.strptime(arrival_date, "%Y-%m-%d").date() if arrival_date else None,
        seat_class=class_map[seat_class],
        price=int(max_price)
    )
    if not flights:
        await bot.send_message(chat_id=message.chat.id, text="Рейсов не найдено")

    result_text = []
    for flight in flights:
        result_text.append(
            f"✈ Рейс {flight.flight_number}\n"
            f"{flight.origin} -> {flight.destination}\n"
            f"{flight.departure_time.strftime('%d.%m %H:%M')} -> {flight.arrival_time.strftime('%d.%m %H:%M')}\n"
            f"Класс {flight.seat_class.name}, Цена: {flight.price}₽"
        )

    await bot.send_message(chat_id=message.chat.id, text="\n---\n".join(result_text))
    clear_search_state(chat_id=message.chat.id)