"""logging setup. one place configures the "booking" logger; modules just call logging.getLogger(__name__)."""

import logging

_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def configure_logging(level: str = "INFO") -> None:
    logger = logging.getLogger("booking")
    logger.setLevel(level.upper())
    # idempotent: app factories run many times in tests and must not stack duplicate handlers
    if not any(getattr(handler, "_booking", False) for handler in logger.handlers):
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(_FORMAT))
        handler._booking = True  # type: ignore[attr-defined]
        logger.addHandler(handler)
