# /ask Можно ли взять кота в самолет?
from skyfly_airlines_6.config import bot
from skyfly_airlines_6.services.ask import ask_deepseek


@bot.message_handler(commands=["ask"])
async def handler_question(message):
    question = message.text.replace('/ask', '').strip()
    if not question:
        await bot.send_message(chat_id=message.chat.id, text="Введите вопрос после команды /ask")
        return

    answer = ask_deepseek(message=question)
    await bot.send_message(chat_id=message.chat.id, text=answer)
