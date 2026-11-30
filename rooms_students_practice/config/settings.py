"""Application configuration loaded from environment variables."""

from dataclasses import dataclass, field
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class DatabaseConfig:
    """MS SQL Server connection settings."""

    server: str
    database: str
    driver: str
    trusted_connection: bool
    trust_server_certificate: bool
    user: str | None = None
    password: str | None = field(default=None, repr=False)


def _get_bool(name: str, default: bool) -> bool:
    """Read a boolean environment variable."""
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes"}


def get_database_config() -> DatabaseConfig:
    """Load and validate database settings from environment variables."""
    server = os.getenv("DB_SERVER", "").strip()
    database = os.getenv("DB_DATABASE", "").strip()
    driver = os.getenv("DB_DRIVER", "ODBC Driver 18 for SQL Server").strip()
    trusted_connection = _get_bool("DB_TRUSTED_CONNECTION", True)
    trust_server_certificate = _get_bool("DB_TRUST_SERVER_CERTIFICATE", True)
    user = os.getenv("DB_USER", "").strip() or None
    password = os.getenv("DB_PASSWORD", "").strip() or None

    if not server:
        raise ValueError("Missing required environment variable: DB_SERVER")
    if not database:
        raise ValueError("Missing required environment variable: DB_DATABASE")
    if not driver:
        raise ValueError("Missing required environment variable: DB_DRIVER")
    if not trusted_connection and (not user or not password):
        raise ValueError(
            "DB_USER and DB_PASSWORD are required when DB_TRUSTED_CONNECTION is disabled"
        )

    return DatabaseConfig(
        server=server,
        database=database,
        driver=driver,
        trusted_connection=trusted_connection,
        trust_server_certificate=trust_server_certificate,
        user=user,
        password=password,
    )
