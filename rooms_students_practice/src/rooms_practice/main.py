"""Command-line entry point for the rooms and students report."""

import argparse
import json
import logging
from pathlib import Path

import pyodbc

from config.settings import get_database_config
from src.rooms_practice.database import MSSQLDatabase
from src.rooms_practice.exporters import JSONExporter, XMLExporter
from src.rooms_practice.loaders import JSONLoader
from src.rooms_practice.repository import MSSQLRepository

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "output"

logger = logging.getLogger(__name__)


def configure_logging() -> None:
    """Configure application logging."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description=(
            "Load rooms and students from JSON files into MS SQL Server "
            "and export the analytical report."
        )
    )
    parser.add_argument("--rooms", required=True, help="Path to the rooms JSON file")
    parser.add_argument(
        "--students", required=True, help="Path to the students JSON file"
    )
    parser.add_argument(
        "--format",
        choices=("xml", "json"),
        required=True,
        help="Report output format",
    )
    return parser.parse_args()


def load_input_data(
    rooms_path: str, students_path: str
) -> tuple[list[dict], list[dict]]:
    """Load rooms and students from the provided JSON files."""
    rooms = JSONLoader(rooms_path).load_file()
    students = JSONLoader(students_path).load_file()
    return rooms, students


def build_report(repository: MSSQLRepository) -> dict[str, list[dict]]:
    """Run all analytical queries and return the report sections."""
    return {
        "rooms_with_student_count": repository.get_rooms_count_students(),
        "top_smallest_avg_age_rooms": repository.get_5rooms_smallest_avg_age(),
        "top_largest_age_diff_rooms": repository.get_5rooms_largest_age_diff(),
        "mixed_sex_rooms": repository.get_rooms_mixed_sex(),
    }


def main() -> None:
    """Load data into the database and export the analytical report."""
    configure_logging()
    args = parse_args()

    try:
        rooms, students = load_input_data(args.rooms, args.students)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        logger.error("Failed to read input files: %s", exc)
        return

    logger.info("Loaded %d rooms and %d students", len(rooms), len(students))

    try:
        db_config = get_database_config()
    except ValueError as exc:
        logger.error("Invalid database configuration: %s", exc)
        return

    exporters = {
        "json": JSONExporter(),
        "xml": XMLExporter(),
    }
    exporter = exporters[args.format]

    try:
        with MSSQLDatabase(db_config) as connection:
            repository = MSSQLRepository(connection)
            repository.create_tables()
            repository.insert_rooms(rooms)
            repository.insert_students(students)
            report = build_report(repository)
    except pyodbc.Error as exc:
        logger.error("Database operation failed: %s", exc)
        return

    output_path = OUTPUT_DIR / f"report.{args.format}"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        exporter.export(report, output_path)
    except OSError as exc:
        logger.error("Failed to write the report: %s", exc)
        return

    logger.info("Report exported to %s", output_path)


if __name__ == "__main__":
    main()
