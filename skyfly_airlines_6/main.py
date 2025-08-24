import asyncio

from skyfly_airlines_6.config import bot

from skyfly_airlines_6.handlers import (
    start,
    account,
    booking,
    dialog,
    faq,
    flights,
    ask
)


async def main():
    await bot.infinity_polling(timeout=10)


if __name__ == "__main__":
    asyncio.run(main())
