"""LAS (Log ASCII Standard) well log file parser for LAS 2.0."""
import re
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CurveInfo:
    name: str
    unit: str = ""
    description: str = ""


@dataclass
class LasFile:
    version: dict = field(default_factory=dict)
    well: dict = field(default_factory=dict)
    curves: list[CurveInfo] = field(default_factory=list)
    params: dict = field(default_factory=dict)
    data: list[list[float]] = field(default_factory=list)
    raw: str = ""

    def curve_names(self) -> list[str]:
        return [c.name for c in self.curves]

    def depth(self) -> list[float]:
        if self.data and self.curves:
            return [row[0] for row in self.data]
        return []

    def values(self, name: str) -> list[float]:
        for i, c in enumerate(self.curves):
            if c.name.upper() == name.upper():
                return [row[i] for row in self.data]
        return []


class LasReader:
    SECTION_PATTERN = re.compile(r'~([VWCPAOWT])')

    def __init__(self, path: str):
        self.path = path

    def read(self, encoding: str = "utf-8") -> LasFile:
        with open(self.path, encoding=encoding, errors="replace") as f:
            text = f.read()

        las = LasFile(raw=text)
        lines = text.split("\n")

        current_section = None

        for line in lines:
            line_stripped = line.strip()
            if not line_stripped or line_stripped.startswith("#"):
                continue

            m = self.SECTION_PATTERN.match(line_stripped)
            if m:
                current_section = m.group(1).upper()
                continue

            if current_section == "V":
                self._parse_line(line, las.version)

            elif current_section == "W":
                self._parse_line(line, las.well)

            elif current_section == "C":
                curve = self._parse_curve(line)
                if curve:
                    las.curves.append(curve)

            elif current_section == "P":
                self._parse_line(line, las.params)

            elif current_section == "A":
                row = self._parse_data_line(line)
                if row is not None:
                    las.data.append(row)

        return las

    def _parse_line(self, line: str, target: dict):
        """Parse a LAS info line: MNEM.UNIT  VALUE  :  DESCRIPTION"""
        line = line.strip()
        if not line:
            return

        # Remove null values
        line = re.sub(r'\s*\.\s*$', '', line)

        m = re.match(r'(\w+)\s*\.\s*(\S*)\s+(.*)', line)
        if not m:
            return

        mnem = m.group(1).strip()
        unit = m.group(2).strip()
        rest = m.group(3).strip()

        # Split on colon
        if ":" in rest:
            value, desc = rest.split(":", 1)
        else:
            value = rest
            desc = ""

        value = value.strip()
        desc = desc.strip()

        # Try numeric conversion
        try:
            value_f = float(value)
            target[mnem] = value_f
        except ValueError:
            target[mnem] = value

        if unit:
            target[f"{mnem}.unit"] = unit
        if desc:
            target[f"{mnem}.desc"] = desc

    def _parse_curve(self, line: str) -> Optional[CurveInfo]:
        """Parse a curve line: MNEM.UNIT : DESCRIPTION"""
        line = line.strip()
        if not line:
            return None

        m = re.match(r'(\w+)\s*\.\s*(\S*)\s*:?\s*(.*)', line)
        if not m:
            return None

        name = m.group(1).strip()
        unit = m.group(2).strip()
        desc = m.group(3).strip()
        return CurveInfo(name=name, unit=unit, description=desc)

    def _parse_data_line(self, line: str) -> Optional[list[float]]:
        """Parse an ASCII data line (space or comma separated numbers)."""
        line = line.strip()
        if not line:
            return None

        # Handle wrapped lines
        if line.startswith("-") or line[0].isdigit() or line[0] == ".":
            parts = re.split(r'[,\s]+', line)
            parts = [p for p in parts if p]
            try:
                return [float(p) for p in parts]
            except ValueError:
                return None
        return None