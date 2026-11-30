"""Report export to JSON and XML files."""

from abc import ABC, abstractmethod
import json
from pathlib import Path
import xml.etree.ElementTree as ET


class BaseExporter(ABC):
    """Interface for report exporters."""

    @abstractmethod
    def export(self, data: dict[str, list[dict]], file_path: str | Path) -> None:
        """Write the report to a file."""


class JSONExporter(BaseExporter):
    """Writes the report as a JSON document."""

    def export(self, data: dict[str, list[dict]], file_path: str | Path) -> None:
        with Path(file_path).open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)


class XMLExporter(BaseExporter):
    """Writes the report as an XML document."""

    def export(self, data: dict[str, list[dict]], file_path: str | Path) -> None:
        root = ET.Element("report")

        for section_name, rows in data.items():
            section = ET.SubElement(root, section_name)
            for row in rows:
                room = ET.SubElement(section, "room")
                for key, value in row.items():
                    field = ET.SubElement(room, str(key))
                    field.text = str(value)

        tree = ET.ElementTree(root)
        ET.indent(tree, space="    ")
        tree.write(str(file_path), encoding="utf-8", xml_declaration=True)
