"""enumerations shared by models, schemas and services."""

from enum import StrEnum


class Role(StrEnum):
    USER = "user"
    ADMIN = "admin"
