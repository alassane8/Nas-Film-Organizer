from __future__ import annotations

import shutil
import logging
from pathlib import Path
from typing import Iterator

from ports.film_storage import FilmStorage

logger = logging.getLogger(__name__)


class FileSystemStorage(FilmStorage):
    def __init__(self, films_folder: Path, video_extensions: frozenset[str]):
        self._films_folder = films_folder
        self._video_extensions = video_extensions

    def is_video(self, path: Path) -> bool:
        return path.is_file() and path.suffix.lower() in self._video_extensions

    def iter_films(self) -> Iterator[Path]:
        if not self._films_folder.exists():
            logger.error("Dossier des films introuvable : %s", self._films_folder)
            return
        for item in self._films_folder.iterdir():
            if self.is_video(item):
                yield item

    def organize(self, source: Path, folder_name: str) -> Path:
        target_dir = self._films_folder / folder_name
        target_dir.mkdir(parents=True, exist_ok=True)

        target = target_dir / f"{folder_name}{source.suffix.lower()}"
        target = self._unique_destination(target)

        shutil.move(str(source), str(target))
        logger.info("Déplacé : %s -> %s", source.name, target)
        return target

    @staticmethod
    def _unique_destination(target: Path) -> Path:
        """Évite d'écraser un fichier existant en suffixant ' (1)', ' (2)'..."""
        if not target.exists():
            return target
        stem, suffix, parent = target.stem, target.suffix, target.parent
        counter = 1
        while True:
            candidate = parent / f"{stem} ({counter}){suffix}"
            if not candidate.exists():
                return candidate
            counter += 1
