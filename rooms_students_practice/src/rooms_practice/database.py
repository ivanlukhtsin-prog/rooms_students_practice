"""MS SQL Server connection management."""

from abc import ABC, abstractmethod
import logging
from types import TracebackType

import pyodbc

from config.settings import DatabaseConfig

logger = logging.getLogger(__name__)


class BaseDatabase(ABC):
    """Database connection interface with context manager support."""

    @abstractmethod
    def connect(self) -> pyodbc.Connection:
        """Open a database connection."""

    @abstractmethod
    def close(self) -> None:
        """Close the database connection."""

    def __enter__(self) -> pyodbc.Connection:
        """Open the connection and return it for use inside a with block."""
        return self.connect()

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Close the connection when the with block exits."""
        self.close()


class MSSQLDatabase(BaseDatabase):
    """MS SQL Server connection configured through DatabaseConfig."""

    def __init__(self, config: DatabaseConfig) -> None:
        self.config = config
        self.connection: pyodbc.Connection | None = None

    def _build_connection_string(self) -> str:
        """Build an ODBC connection string from the configuration."""
        parts = [
            f"DRIVER={{{self.config.driver}}}",
            f"SERVER={self.config.server}",
            f"DATABASE={self.config.database}",
            "TrustServerCertificate="
            f"{'yes' if self.config.trust_server_certificate else 'no'}",
        ]

        if self.config.trusted_connection:
            parts.append("Trusted_Connection=yes")
        else:
            parts.append(f"UID={self.config.user}")
            parts.append(f"PWD={self.config.password}")

        return ";".join(parts) + ";"

    def connect(self) -> pyodbc.Connection:
        """Open a connection to the configured MS SQL Server database."""
        self.connection = pyodbc.connect(self._build_connection_string())
        logger.info(
            "Connected to database %s on %s",
            self.config.database,
            self.config.server,
        )
        return self.connection

    def close(self) -> None:
        """Close the connection if it is open."""
        if self.connection is not None:
            self.connection.close()
            self.connection = None
            logger.info("Database connection closed")
