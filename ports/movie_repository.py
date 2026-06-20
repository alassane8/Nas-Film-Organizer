from __future__ import annotations

from abc import ABC, abstractmethod

from domain.movie import Movie


class MovieRepository(ABC):
    @abstractmethod
    def get(self, movie_id: int) -> Movie | None:
        """Renvoie le film déjà enregistré pour cet id, ou None."""
        raise NotImplementedError

    @abstractmethod
    def save(self, movie: Movie) -> None:
        """Enregistre (ou met à jour) un film dans le catalogue."""
        raise NotImplementedError
