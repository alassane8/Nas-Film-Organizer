from __future__ import annotations

import logging
from pathlib import Path

from config import Settings
from composition import build_service
from adapters.watcher import FilmsWatcher

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(Path(__file__).with_name("films-organizer.log"), encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def main() -> None:
    settings = Settings.from_env()
    service = build_service(settings)

    logger.info("Traitement des films déjà présents dans %s ...", settings.films_folder)
    service.scan_existing()
    logger.info("Terminé.")

    FilmsWatcher(settings.films_folder, service).run()


if __name__ == "__main__":
    main()
