from __future__ import annotations

import logging
from pathlib import Path

from domain.movie import Movie
from domain.filename import parse_filename
from ports.metadata_provider import MetadataProvider
from ports.film_storage import FilmStorage
from ports.movie_repository import MovieRepository

logger = logging.getLogger(__name__)


class OrganizerService:
    def __init__(
        self,
        provider: MetadataProvider,
        storage: FilmStorage,
        repository: MovieRepository,
    ):
        self._provider = provider
        self._storage = storage
        self._repository = repository

    def process_file(self, path: Path) -> Movie | None:
        """Identifie un film via TMDB et le range. Renvoie le Movie ou None."""
        if not self._storage.is_video(path):
            return None

        title, year = parse_filename(path.stem)
        logger.info("Analyse de '%s' -> titre='%s', année=%s", path.name, title, year)

        movie = self._provider.search(title, year)
        if movie is None:
            logger.warning("Film non identifié, fichier laissé en place : %s", path.name)
            return None

        existing = self._repository.get(movie.id)
        if existing is not None:
            movie.created_at = existing.created_at
            movie.touch()

        self._storage.organize(path, movie.folder_name)
        self._repository.save(movie)
        return movie

    def scan_existing(self) -> None:
        """Traite tous les films déjà présents (au démarrage)."""
        for item in self._storage.iter_films():
            self.process_file(item)
