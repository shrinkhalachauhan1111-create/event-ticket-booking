"""demo data for local runs and screenshots. idempotent: existing accounts and event codes are left alone."""

from dataclasses import dataclass
from datetime import datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session, sessionmaker

from booking.core.clock import Clock
from booking.core.security import PasswordHasher
from booking.domain.enums import Category, Role
from booking.repositories.bookings import BookingRepository
from booking.repositories.events import EventRepository
from booking.repositories.users import UserRepository
from booking.services.auth import AuthService
from booking.services.bookings import BookingService
from booking.services.events import EventService, NewEvent

DEMO_ADMIN = ("admin@demo.dev", "admin1234", "Demo Admin")
DEMO_USER = ("user@demo.dev", "user1234", "Demo User")
# the demo venues are in india, so start hours are local evening times, stored as utc like everything else
VENUE_TZ = ZoneInfo("Asia/Kolkata")


@dataclass(frozen=True)
class DemoEvent:
    code: str
    name: str
    venue: str
    category: Category
    days_ahead: int
    hour: int
    price: str
    seats: int


CATALOGUE = [
    DemoEvent("ARIJIT-MUM", "Arijit Singh Live", "NSCI Dome, Mumbai", Category.CONCERT, 6, 19, "2499.00", 180),
    DemoEvent("JAZZ-BLR", "Bangalore Jazz Nights", "Windmills, Bengaluru", Category.CONCERT, 11, 20, "1200.00", 60),
    DemoEvent("INDIE-DEL", "Indie Fest Delhi", "Jawaharlal Nehru Stadium", Category.CONCERT, 24, 17, "1799.00", 0),
    DemoEvent(
        "PYCON-IN",
        "PyCon India",
        "Hyderabad International Convention Centre",
        Category.CONFERENCE,
        15,
        9,
        "3500.00",
        400,
    ),
    DemoEvent("REACTCONF", "React India Conference", "Taj Vivanta, Goa", Category.CONFERENCE, 33, 10, "5999.00", 250),
    DemoEvent("IPL-OPEN", "IPL Opening Match", "Wankhede Stadium, Mumbai", Category.SPORTS, 9, 19, "1500.00", 900),
    DemoEvent("ISL-FINAL", "ISL Final", "Salt Lake Stadium, Kolkata", Category.SPORTS, 41, 19, "800.00", 1200),
    DemoEvent("HAMLET-PRT", "Hamlet", "Prithvi Theatre, Mumbai", Category.THEATRE, 4, 20, "650.00", 12),
    DemoEvent("MUGHAL-E", "Mughal-e-Azam: The Musical", "NCPA, Mumbai", Category.THEATRE, 19, 19, "2200.00", 300),
    DemoEvent("STANDUP-BLR", "Stand-up Comedy Night", "Bengaluru Comedy Club", Category.OTHER, 3, 21, "499.00", 40),
    DemoEvent("FOODFEST", "Street Food Festival", "Jio World Garden, Mumbai", Category.OTHER, 27, 12, "299.00", 2000),
    DemoEvent("TECHSUMMIT", "Bengaluru Tech Summit", "BIEC, Bengaluru", Category.CONFERENCE, 52, 9, "0.00", 1500),
]


def seed(factory: sessionmaker[Session], hasher: PasswordHasher, clock: Clock) -> list[str]:
    """create demo accounts, events and a couple of bookings. returns a log of what was created."""
    created: list[str] = []
    with factory.begin() as session:
        users = UserRepository(session)
        auth = AuthService(users, hasher)
        for (email, password, name), role in ((DEMO_ADMIN, Role.ADMIN), (DEMO_USER, Role.USER)):
            if users.get_by_email(email) is None:
                auth.register(email=email, full_name=name, password=password, role=role)
                created.append(f"{role.value} {email}")

        events = EventService(EventRepository(session), clock)
        now = clock.now()
        for demo in CATALOGUE:
            if EventRepository(session).code_exists(demo.code):
                continue
            day = now.astimezone(VENUE_TZ).date() + timedelta(days=demo.days_ahead)
            starts = datetime.combine(day, time(demo.hour), tzinfo=VENUE_TZ)
            events.create(
                NewEvent(demo.code, demo.name, demo.venue, demo.category, starts, Decimal(demo.price), demo.seats)
            )
            created.append(f"event {demo.code}")

        demo_user = users.get_by_email(DEMO_USER[0])
        bookings = BookingService(EventRepository(session), BookingRepository(session), clock)
        if demo_user is not None and not bookings.for_user(demo_user.id):
            for code, tickets in (("HAMLET-PRT", 2), ("PYCON-IN", 1)):
                event_ids = EventRepository(session).ids_by_code([code])
                if event_ids:
                    bookings.book(user_id=demo_user.id, event_id=event_ids[0], tickets=tickets)
                    created.append(f"booking {code} x{tickets}")
    return created
