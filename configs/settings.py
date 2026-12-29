import os
from pathlib import Path

from dotenv import load_dotenv


def get_bool(key: str, default: bool = False) -> bool:
    """Read and validate a Boolean environment variable."""

    value = os.getenv(key)

    if value is None:
        return default

    value = value.strip().lower()

    if value in {"true", "1", "yes", "on"}:
        return True

    if value in {"false", "0", "no", "off"}:
        return False

    raise ValueError(
        f"Invalid Boolean value for environment variable '{key}'"
    )


def get_int(
    key: str,
    default: int,
    min_value: int | None = None,
    max_value: int | None = None,
) -> int:
    """Read and validate an integer environment variable."""

    value = os.getenv(key)

    if value is None:
        number = default
    else:
        try:
            number = int(value.strip())
        except ValueError as exc:
            raise ValueError(
                f"Environment variable '{key}' must be an integer"
            ) from exc

    if min_value is not None and number < min_value:
        raise ValueError(
            f"Environment variable '{key}' must be at least {min_value}"
        )

    if max_value is not None and number > max_value:
        raise ValueError(
            f"Environment variable '{key}' must be at most {max_value}"
        )

    return number


BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(dotenv_path=ENV_FILE, override=False)


# Application configuration
APP_NAME = os.getenv("APP_NAME", "Langtang AI Platform")
APP_ENV = os.getenv("APP_ENV", "development")
APP_DEBUG = get_bool("APP_DEBUG", default=False)


# Backend configuration
API_HOST = os.getenv("API_HOST", "127.0.0.1")

API_PORT = get_int(
    "API_PORT",
    default=8000,
    min_value=1,
    max_value=65535,
)


# PostgreSQL configuration
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")

POSTGRES_PORT = get_int(
    "POSTGRES_PORT",
    default=5432,
    min_value=1,
    max_value=65535,
)

POSTGRES_DB = os.getenv("POSTGRES_DB", "langtang_db")
POSTGRES_USER = os.getenv("POSTGRES_USER", "langtang_user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
