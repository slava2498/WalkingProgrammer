import asyncio

from air_travel_bot.config import bot

from air_travel_bot.handlers import (
    start,
    account,
    booking,
    dialog,
    faq,
    flights
)


async def main():
    await bot.infinity_polling(timeout=10)


if __name__ == "__main__":
    asyncio.run(main())
