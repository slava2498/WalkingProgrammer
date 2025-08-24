import datetime
from typing import Optional, List

from skyfly_airlines_6.db.init_db import SessionLocal
from skyfly_airlines_6.db.models import SeatClass, Flight, Ticket
import sqlalchemy as sa


async def search_flights(
    origin: str,
    destination: str,
    departure_time: datetime.date,
    arrival_time: Optional[datetime.date],
    seat_class: SeatClass,
    price: int
) -> List:
    filters = [
        Flight.origin == origin,
        Flight.destination == destination,
        Flight.departure_time.cast(sa.Date) >= departure_time,
        Ticket.seat_class == seat_class,
        Ticket.price <= price,
        Ticket.available.is_(sa.true()),
    ]
    if arrival_time is not None:
        filters.append(Flight.arrival_time.cast(sa.Date) >= arrival_time)

    async with SessionLocal() as session:
        flight_res = await session.execute(
            sa.select(
                Flight.flight_number,
                Flight.departure_time,
                Flight.arrival_time,
                Flight.origin,
                Flight.destination,
                Ticket.seat_class,
                Ticket.price
            )
            .select_from(Flight)
            .join(Ticket, Ticket.flight_id == Flight.id)
            .where(sa.and_(*filters))
        )
        flights = flight_res.all()

        if not flights:
            return []

        return flights


async def get_seats(flight_number: str, seat_class: str) -> List[str]:
    async with SessionLocal() as session:
        ticket_query = await session.execute(
            sa.select(Ticket.seat_number)
            .select_from(Ticket)
            .join(Flight, Flight.id == Ticket.flight_id)
            .where(sa.and_(
                Flight.flight_number == flight_number,
                Ticket.seat_class == seat_class,
                Ticket.available.is_(sa.true()),
            ))
        )

        tickets = ticket_query.all()
        if not tickets:
            return []

        return [ticket.seat_number for ticket in tickets]


async def get_price(flight_number: str, seat_class: str) -> Optional[int]:
    async with SessionLocal() as session:
        price_query = await session.execute(
            sa.select(Ticket.price)
            .select_from(Ticket)
            .join(Flight, Flight.id == Ticket.flight_id)
            .where(sa.and_(
                Flight.flight_number == flight_number,
                Ticket.seat_class == seat_class,
                Ticket.available.is_(sa.true()),
            ))
        )

        price = price_query.first()
        if not price:
            return None

        return price.price


async def get_price_by_seat_number(seat_number: str) -> int:
    async with SessionLocal() as session:
        ticket_q = await session.execute(
            sa.select(Ticket.price)
            .select_from(Ticket)
            .where(Ticket.seat_number == seat_number)
        )
        price = ticket_q.scalar()
        return price
