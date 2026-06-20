from __future__ import annotations

from abc import ABC, abstractmethod

from domain.movie import Movie


class MetadataProvider(ABC):
    @abstractmethod
    def search(self, title: str, year: str | None) -> Movie | None:
        """Cherche un film par titre (+ année) et renvoie un Movie, ou None."""
        raise NotImplementedError
