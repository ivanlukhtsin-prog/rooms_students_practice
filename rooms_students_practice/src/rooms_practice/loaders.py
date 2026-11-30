"""Input file loading."""

from abc import ABC, abstractmethod
import json
from pathlib import Path


class BaseLoader(ABC):
    """Interface for loading records from an input file."""

    @abstractmethod
    def load_file(self) -> list[dict]:
        """Read the file and return its records."""


class JSONLoader(BaseLoader):
    """Loads records from a JSON array."""

    def __init__(self, file_path: str | Path) -> None:
        self.file_path = Path(file_path)

    def load_file(self) -> list[dict]:
        """Read a JSON file and return the parsed records."""
        with self.file_path.open(encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError(f"{self.file_path} must contain a JSON array")

        return data
