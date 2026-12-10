"""declarative base shared by every orm model."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
