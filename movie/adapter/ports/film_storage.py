from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Iterator


class FilmStorage(ABC):
    @abstractmethod
    def is_video(self, path: Path) -> bool:
        """Indique si le chemin pointe vers un fichier vidéo."""
        raise NotImplementedError

    @abstractmethod
    def iter_films(self) -> Iterator[Path]:
        """Itère sur les fichiers vidéo présents à la racine du dossier Films."""
        raise NotImplementedError

    @abstractmethod
    def organize(self, source: Path, folder_name: str) -> Path:
        """Crée le dossier « folder_name » et y déplace le fichier renommé.

        Renvoie le chemin de destination final.
        """
        raise NotImplementedError
