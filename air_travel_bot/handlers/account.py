from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

from air_travel_bot.config import bot
from air_travel_bot.services.dialog import save_dialog_step
from air_travel_bot.services.user_service import get_balance


@bot.message_handler(func=lambda message: message.text == '👤 Личный кабинет')
async def handle_profile(message):
    balance = await get_balance(chat_id=message.chat.id)
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("Пополнить баланс", callback_data="top_up_balance"))
    markup.add(InlineKeyboardButton("Отменить бронирование", callback_data="cancel_booking"))
    await bot.send_message(
        chat_id=message.chat.id,
        text=f"Ваш баланс: {balance}",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data == 'top_up_balance')
async def handle_top_up_balance(message):
    await bot.send_message(
        chat_id=message.message.chat.id,
        text="Введите сумму пополнения",
    )
    await save_dialog_step(chat_id=message.message.chat.id, step_name='waiting_for_topup', context={})