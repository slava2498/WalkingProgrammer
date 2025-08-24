from skyfly_airlines_6.config import bot
from skyfly_airlines_6.services.booking import get_my_bookings
from skyfly_airlines_6.services.dialog import save_dialog_step


@bot.message_handler(func=lambda message: message.text == '🎟 Забронировать билет')
async def handle_flight_number(message):
    await save_dialog_step(chat_id=message.chat.id, step_name='select_flight', context={})
    await bot.send_message(chat_id=message.chat.id, text="Введите номер рейса")


@bot.message_handler(func=lambda message: message.text == '📋 Мои бронирования')
async def handle_bookings(message):
    bookings = await get_my_bookings(chat_id=message.chat.id)
    if not bookings:
        await bot.send_message(chat_id=message.chat.id, text="У вас пока нет бронирований")
        return

    result_text = []
    for booking in bookings:
        result_text.append(
            f"✅ Рейс {booking.flight_number}, ID: {booking.id}\n"
            f"{booking.origin} -> {booking.destination}\n"
            f"{booking.departure_time.strftime('%d.%m %H:%M')} -> {booking.arrival_time.strftime('%d.%m %H:%M')}\n"
            f"Класс {booking.seat_class.name}, Цена: {booking.price}₽"
        )

    await bot.send_message(chat_id=message.chat.id, text="\n---\n".join(result_text))


@bot.callback_query_handler(func=lambda call: call.data == 'cancel_booking')
async def handle_cancel_booking(message):
    await bot.send_message(
        chat_id=message.message.chat.id,
        text="Введите ID бронирования",
    )
    await save_dialog_step(chat_id=message.message.chat.id, step_name='waiting_for_cancel_id', context={})