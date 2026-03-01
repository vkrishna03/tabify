"""Logging configuration with loguru."""

import sys
import time
from contextlib import contextmanager

from loguru import logger

# Remove default handler on import
logger.remove()

_FORMAT = (
    "<green>{time:HH:mm:ss}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{extra[module]: <12}</cyan> | "
    "<level>{message}</level>"
)


def setup_logging(verbose: bool = False) -> None:
    """Configure loguru with colored output."""
    logger.remove()
    level = "DEBUG" if verbose else "INFO"
    logger.add(
        sys.stderr,
        format=_FORMAT,
        level=level,
        colorize=True,
    )


def get_logger(module: str):
    """Get a logger bound to a specific module name."""
    return logger.bind(module=module)


@contextmanager
def timed(operation: str, module: str = "tabify"):
    """Context manager that logs elapsed time for an operation."""
    log = get_logger(module)
    log.info(f"{operation}...")
    start = time.perf_counter()
    try:
        yield
    except Exception:
        elapsed = time.perf_counter() - start
        log.error(f"{operation} failed after {elapsed:.1f}s")
        raise
    else:
        elapsed = time.perf_counter() - start
        log.success(f"{operation} done ({elapsed:.1f}s)")
