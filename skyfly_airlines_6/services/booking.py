import datetime

from skyfly_airlines_6.db.init_db import SessionLocal
from skyfly_airlines_6.db.models import Ticket, User, Booking, Flight

import sqlalchemy as sa

from skyfly_airlines_6.services.user_service import top_up_balance


async def booking(seat_number: str, chat_id: str):
    async with SessionLocal() as session:
        await session.execute(
            sa.update(Ticket)
            .values({Ticket.available: sa.false()})
            .where(Ticket.seat_number == seat_number)
        )

        user_q = await session.execute(
            sa.select(User.id)
            .select_from(User)
            .where(User.chat_id == chat_id)
        )
        user = user_q.first()

        ticket_q = await session.execute(
            sa.select(Ticket.id)
            .select_from(Ticket)
            .where(Ticket.seat_number == seat_number)
        )
        ticket = ticket_q.first()

        await session.execute(
            sa.insert(Booking)
            .values({
                Booking.user_id: user.id,
                Booking.ticket_id: ticket.id,
            })
        )

        await session.commit()


async def cancel_booking(chat_id: str, book_id: int) -> bool:
    async with SessionLocal() as session:
        user_q = await session.execute(
            sa.select(User.id)
            .select_from(User)
            .where(User.chat_id == chat_id)
        )
        user = user_q.first()

        booking_data = await session.execute(
            sa.select(Flight.departure_time, Ticket.price, Ticket.id)
            .select_from(Booking)
            .join(Ticket, Ticket.id == Booking.ticket_id)
            .join(Flight, Flight.id == Ticket.flight_id)
            .where(sa.and_(
                Booking.user_id == user.id,
                Booking.id == book_id
            ))
        )
        result = booking_data.first()
        if not result or result.departure_time - datetime.datetime.now() < datetime.timedelta(hours=24):
            return False

        refund_amount = result.price * 0.8
        await top_up_balance(chat_id=chat_id, amount=refund_amount)

        await session.execute(
            sa.update(Ticket)
            .values({Ticket.available: sa.true()})
            .where(Ticket.id == result.id)
        )

        await session.execute(
            sa.delete(Booking)
            .where(sa.and_(
                Booking.user_id == user.id,
                Booking.id == book_id
            ))
        )
        await session.commit()

        return True


async def get_my_bookings(chat_id: str):
    async with SessionLocal() as session:
        booking_res = await session.execute(
            sa.select(
                Booking.id,
                Flight.flight_number,
                Flight.departure_time,
                Flight.arrival_time,
                Flight.origin,
                Flight.destination,
                Ticket.seat_class,
                Ticket.price
            )
            .select_from(Booking)
            .join(Ticket, Ticket.id == Booking.ticket_id)
            .join(Flight, Flight.id == Ticket.flight_id)
            .join(User, User.id == Booking.user_id)
            .where(User.chat_id == chat_id)
        )
        bookings = booking_res.all()
        return bookings
