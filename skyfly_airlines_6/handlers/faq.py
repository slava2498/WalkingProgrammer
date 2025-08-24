from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

from skyfly_airlines_6.config import bot

faq_sections = {
    'faq_documents': (
        "🛂 *Документы для перелёта*\n\n"
        "— Какие документы нужны для внутренних рейсов?\n📎 Паспорт РФ или водительское удостоверение.\n\n"
        "— Какие документы нужны для международных рейсов?\n📎 Загранпаспорт и виза (если требуется).\n\n"
        "— Можно ли лететь по загранпаспорту внутри России?\n✅ Да, можно.\n\n"
        "— Нужна ли виза для поездки в США?\n📎 Да, требуется туристическая виза B1/B2 или ESTA."
    ),
    'faq_baggage': (
        "🛄 *Багаж и ручная кладь*\n\n"
        "— Сколько багажа включено в билет?\n💼 1 место до 23 кг (Стандарт/Премиум).\n\n"
        "— Что с ручной кладью?\n👜 1 место до 10 кг + личный предмет.\n\n"
        "— Спортинвентарь?\n🎿 С доплатой.\n\n"
        "— Что нельзя в ручной клади?\n❌ Жидкости >100 мл, острые предметы и опасные вещества.\n\n"
        "— Лекарства?\n✅ С рецептом, оригинальная упаковка (если >100 мл)."
    ),
    'faq_animals': (
        "🐾 *Перевозка животных*\n\n"
        "— Можно ли взять питомца?\n🐶 Да. В салоне — до 8 кг, крупные — в багаж.\n\n"
        "— Документы?\n📋 Ветпаспорт и справка по форме №1 ВЕТ для международных.\n\n"
        "— Экзотические животные?\n🔍 Только с разрешения авиакомпании."
    ),
    'faq_meals': (
        "🍽 *Питание на борту*\n\n"
        "— Бесплатное питание?\n🥪 В 'Экономе' — напитки, в 'Премиуме' — горячее.\n\n"
        "— Своя еда?\n✅ Можно, без жидкостей >100 мл.\n\n"
        "— Спецпитание (детское, вегетарианское, халяль)?\n🍱 Заказ за 24 часа до вылета."
    ),
    'faq_checkin': (
        "🕰 *Регистрация и посадка*\n\n"
        "— Онлайн-регистрация?\n📲 Открыта за 24 часа, закрывается за 2 часа.\n\n"
        "— Во сколько быть в аэропорту?\n⏱ За 2 часа (внутренний) или 3 часа (международный).\n\n"
        "— Опоздание?\n🚀 Возможна ускоренная регистрация за доплату.\n\n"
        "— Выбор места?\n✅ Доступен при бронировании или онлайн."
    ),
    'faq_support': (
        "📞 *Связь и поддержка*\n\n"
        "— Изменить дату/время?\n🔄 Только при гибком тарифе.\n\n"
        "— Возврат билета?\n💸 Только в тарифе 'Премиум'.\n\n"
        "— Задержка рейса?\n🍔 Питание или новый рейс, если задержка >3 часов.\n\n"
        "— Wi-Fi на борту?\n🌐 Да, в бизнес-классе и на международных рейсах."
    )
}


@bot.message_handler(func=lambda message: message.text == 'ℹ️ FAQ')
async def handle_faq(message):
    keyboard = InlineKeyboardMarkup()
    keyboard.add(InlineKeyboardButton("🛂 Документы", callback_data='faq_documents'))
    keyboard.add(InlineKeyboardButton("🛄 Багаж и ручная кладь", callback_data='faq_baggage'))
    keyboard.add(InlineKeyboardButton("🐾 Перевозка животных", callback_data='faq_animals'))
    keyboard.add(InlineKeyboardButton("🍽 Питание на борту", callback_data='faq_meals'))
    keyboard.add(InlineKeyboardButton("🕰 Регистрация и посадка", callback_data='faq_checkin'))
    keyboard.add(InlineKeyboardButton("📞 Связь и поддержка", callback_data='faq_support'))
    keyboard.add(InlineKeyboardButton("🔙 Назад в меню", callback_data='main_menu'))

    await bot.send_message(
        chat_id=message.chat.id,
        text="📌 *Часто задаваемые вопросы*\n\nВыберите интересующую категорию:",
        reply_markup=keyboard,
        parse_mode='Markdown'
    )


@bot.callback_query_handler(func=lambda call: call.data in faq_sections)
async def faq_section_handler(call):
    section_text = faq_sections[call.data]
    await bot.send_message(
        chat_id=call.message.chat.id,
        text=section_text,
        parse_mode='Markdown'
    )
