from __future__ import annotations

import json
import logging
from pathlib import Path
from datetime import date, datetime

from domain.movie import Movie
from ports.movie_repository import MovieRepository

logger = logging.getLogger(__name__)


class JsonMovieRepository(MovieRepository):
    def __init__(self, catalog_file: Path):
        self._catalog_file = catalog_file
        self._catalog: dict[int, Movie] = self._load()

    def get(self, movie_id: int) -> Movie | None:
        return self._catalog.get(movie_id)

    def save(self, movie: Movie) -> None:
        self._catalog[movie.id] = movie
        self._flush()

    def _load(self) -> dict[int, Movie]:
        if not self._catalog_file.exists():
            return {}
        try:
            raw = json.loads(self._catalog_file.read_text(encoding="utf-8"))
            return {int(k): self._from_dict(v) for k, v in raw.items()}
        except (json.JSONDecodeError, KeyError, ValueError) as exc:
            logger.warning("Catalogue illisible (%s), on repart à vide.", exc)
            return {}

    def _flush(self) -> None:
        try:
            self._catalog_file.parent.mkdir(parents=True, exist_ok=True)
            data = {str(k): self._to_dict(v) for k, v in self._catalog.items()}
            self._catalog_file.write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except OSError as exc:
            logger.error("Impossible d'écrire le catalogue : %s", exc)

    @staticmethod
    def _to_dict(movie: Movie) -> dict:
        return {
            "id": movie.id,
            "name": movie.name,
            "release_date": movie.release_date.isoformat() if movie.release_date else None,
            "created_at": movie.created_at.isoformat(),
            "updated_at": movie.updated_at.isoformat(),
        }

    @staticmethod
    def _from_dict(d: dict) -> Movie:
        return Movie(
            id=d["id"],
            name=d["name"],
            release_date=date.fromisoformat(d["release_date"]) if d.get("release_date") else None,
            created_at=datetime.fromisoformat(d["created_at"]),
            updated_at=datetime.fromisoformat(d["updated_at"]),
        )
