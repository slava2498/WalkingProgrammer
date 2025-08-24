from telebot.types import ReplyKeyboardMarkup

from skyfly_airlines_6.config import bot
from skyfly_airlines_6.services.user_service import add_user


@bot.message_handler(commands=['start'])
async def handle_start(message):
    await add_user(
        chat_id=message.chat.id,
        username=message.chat.username,
        first_name=message.chat.first_name,
        last_name=message.chat.last_name
    )

    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add('🎟 Забронировать билет')
    markup.add('✈ Поиск билетов', '📋 Мои бронирования')
    markup.add('ℹ️ FAQ', '👤 Личный кабинет')

    await bot.send_message(
        chat_id=message.chat.id,
        text="Добро пожаловать в SkyFly Airlines!",
        reply_markup=markup
    )