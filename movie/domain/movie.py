from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime

from domain.filename import sanitize_name


@dataclass
class Movie:
    id: int
    name: str
    release_date: date | None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    @property
    def year(self) -> str:
        return str(self.release_date.year) if self.release_date else "Unknown"

    @property
    def folder_name(self) -> str:
        return sanitize_name(f"{self.name} ({self.year})")

    def touch(self) -> None:
        self.updated_at = datetime.now()
