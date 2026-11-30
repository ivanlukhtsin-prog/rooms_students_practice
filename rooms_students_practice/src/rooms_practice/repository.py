"""Database schema management, data loading and analytical SQL queries."""

from abc import ABC, abstractmethod
import logging
from pathlib import Path

import pyodbc

logger = logging.getLogger(__name__)

SQL_DIR = Path(__file__).resolve().parents[2] / "sql"
SCHEMA_FILE = SQL_DIR / "schema.sql"
INDEXES_FILE = SQL_DIR / "indexes.sql"
QUERIES_DIR = SQL_DIR / "queries"

QUERY_FILES = {
    "rooms_with_student_count": QUERIES_DIR / "rooms_with_student_count.sql",
    "smallest_avg_age_rooms": QUERIES_DIR / "smallest_avg_age_rooms.sql",
    "largest_age_diff_rooms": QUERIES_DIR / "largest_age_diff_rooms.sql",
    "mixed_sex_rooms": QUERIES_DIR / "mixed_sex_rooms.sql",
}


class BaseStorage(ABC):
    """Creates the database schema and loads input records."""

    @abstractmethod
    def create_tables(self) -> None:
        """Create the rooms and students tables and their indexes."""

    @abstractmethod
    def insert_rooms(self, rooms: list[dict]) -> None:
        """Insert room records."""

    @abstractmethod
    def insert_students(self, students: list[dict]) -> None:
        """Insert student records."""


class BaseAnalytics(ABC):
    """Analytical queries required by the task."""

    @abstractmethod
    def get_rooms_count_students(self) -> list[dict]:
        """List of rooms and the number of students in each of them."""

    @abstractmethod
    def get_5rooms_smallest_avg_age(self) -> list[dict]:
        """Five rooms with the smallest average age of students."""

    @abstractmethod
    def get_5rooms_largest_age_diff(self) -> list[dict]:
        """Five rooms with the largest difference in the age of students."""

    @abstractmethod
    def get_rooms_mixed_sex(self) -> list[dict]:
        """List of rooms where students of different sexes live."""


class MSSQLRepository(BaseStorage, BaseAnalytics):
    """Repository for the rooms and students tables."""

    def __init__(self, connection: pyodbc.Connection) -> None:
        self.connection = connection

    @staticmethod
    def _read_sql_file(file_path: Path) -> str:
        """Read a SQL script from disk."""
        return file_path.read_text(encoding="utf-8")

    def _execute_script(self, file_path: Path) -> None:
        """Execute a multi-statement SQL script."""
        with self.connection.cursor() as cursor:
            cursor.execute(self._read_sql_file(file_path))
        self.connection.commit()

    def create_tables(self) -> None:
        """Create the tables and indexes defined in the sql directory."""
        self._execute_script(SCHEMA_FILE)
        self._execute_script(INDEXES_FILE)
        logger.info("Tables and indexes created successfully")

    def insert_rooms(self, rooms: list[dict]) -> None:
        """Insert room records into the rooms table."""
        if not rooms:
            return

        query = "INSERT INTO dbo.rooms (id, name) VALUES (?, ?);"
        params = [(room["id"], room["name"]) for room in rooms]

        with self.connection.cursor() as cursor:
            cursor.executemany(query, params)
        self.connection.commit()
        logger.info("Inserted %d rooms into the database", len(rooms))

    def insert_students(self, students: list[dict]) -> None:
        """Insert student records into the students table."""
        if not students:
            return

        query = (
            "INSERT INTO dbo.students (id, name, birthday, room, sex) "
            "VALUES (?, ?, ?, ?, ?);"
        )
        params = [
            (
                student["id"],
                student["name"],
                student["birthday"],
                student["room"],
                student["sex"],
            )
            for student in students
        ]

        with self.connection.cursor() as cursor:
            cursor.executemany(query, params)
        self.connection.commit()
        logger.info("Inserted %d students into the database", len(students))

    def _execute_select(self, query: str) -> list[dict]:
        """Execute a SELECT statement and return rows as dictionaries."""
        with self.connection.cursor() as cursor:
            cursor.execute(query)
            columns = [column[0] for column in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def _execute_select_file(self, query_name: str) -> list[dict]:
        """Execute a SELECT statement stored in the sql/queries directory."""
        return self._execute_select(self._read_sql_file(QUERY_FILES[query_name]))

    def get_rooms_count_students(self) -> list[dict]:
        """List of rooms and the number of students in each of them."""
        return self._execute_select_file("rooms_with_student_count")

    def get_5rooms_smallest_avg_age(self) -> list[dict]:
        """Five rooms with the smallest average age of students."""
        return self._execute_select_file("smallest_avg_age_rooms")

    def get_5rooms_largest_age_diff(self) -> list[dict]:
        """Five rooms with the largest difference in the age of students."""
        return self._execute_select_file("largest_age_diff_rooms")

    def get_rooms_mixed_sex(self) -> list[dict]:
        """List of rooms where students of different sexes live."""
        return self._execute_select_file("mixed_sex_rooms")
