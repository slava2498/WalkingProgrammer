from air_travel_bot.config import bot
from air_travel_bot.handlers.dto import class_map
from air_travel_bot.services.booking import booking, cancel_booking
from air_travel_bot.services.dialog import save_dialog_step, delete_dialog, get_dialog_step, get_dialog_context
from air_travel_bot.services.flight_info import get_seats, get_price, get_price_by_seat_number
from air_travel_bot.services.user_service import get_balance, write_off_balance, top_up_balance


@bot.message_handler(func=get_dialog_step)
async def handle_dialog_control(message):
    step_name = await get_dialog_step(message)
    if step_name == "select_flight":
        context = {'flight_number': message.text}
        await save_dialog_step(chat_id=message.chat.id, step_name='select_class', context=context)
        await bot.send_message(chat_id=message.chat.id, text="Выберите класс места (эконом/комфорт/бизнес)")

    elif step_name == "select_class":
        context = await get_dialog_context(chat_id=message.chat.id)
        context['seat_class'] = message.text

        seats = await get_seats(flight_number=context['flight_number'], seat_class=class_map[message.text])
        if not seats:
            await bot.send_message(chat_id=message.chat.id, text="Свободных мест нет для этого класса")
            await delete_dialog(chat_id=message.chat.id)
            return

        price = await get_price(flight_number=context['flight_number'], seat_class=class_map[message.text])
        balance = await get_balance(chat_id=message.chat.id)
        if balance < price:
            return await bot.send_message(
                chat_id=message.chat.id,
                text="Недостаточно средств"
            )

        await save_dialog_step(chat_id=message.chat.id, step_name='select_seat', context=context)
        await bot.send_message(
            chat_id=message.chat.id,
            text=f"Свободные места: {', '.join(seats)}\nВыберите место для бронирования"
        )

    elif step_name == "select_seat":
        await booking(chat_id=message.chat.id, seat_number=message.text)
        await bot.send_message(
            chat_id=message.chat.id,
            text="✅ Билет успешно забронирован!"
        )
        price = await get_price_by_seat_number(seat_number=message.text)
        await write_off_balance(chat_id=message.chat.id, amount=price)
        await delete_dialog(chat_id=message.chat.id)

    elif step_name == "waiting_for_topup":
        try:
            int(message.text)
        except:
            await bot.send_message(
                chat_id=message.chat.id,
                text="Введите целое число"
            )
            return

        await top_up_balance(chat_id=message.chat.id, amount=int(message.text))
        await bot.send_message(
            chat_id=message.chat.id,
            text=f"Счет пополнен на {message.text}"
        )
        await delete_dialog(chat_id=message.chat.id)

    elif step_name == "waiting_for_cancel_id":
        try:
            int(message.text)
        except:
            await bot.send_message(
                chat_id=message.chat.id,
                text="Введите целое число"
            )
            return

        result = await cancel_booking(chat_id=message.chat.id, book_id=int(message.text))
        if not result:
            await bot.send_message(
                chat_id=message.chat.id,
                text="Бронирование не найдено или до бронирования осталось меньше 24-ех часов"
            )
        await bot.send_message(
            chat_id=message.chat.id,
            text="Бронирование отменено, средства возвращены на ваш счет"
        )

        await delete_dialog(chat_id=message.chat.id)