from __future__ import annotations

import logging
from datetime import datetime

import requests

from domain.movie import Movie
from ports.metadata_provider import MetadataProvider

logger = logging.getLogger(__name__)

_SEARCH_URL = "https://api.themoviedb.org/3/search/movie"


class TmdbMetadataProvider(MetadataProvider):
    def __init__(self, api_key: str, language: str = "fr-FR", timeout: int = 15):
        self._api_key = api_key
        self._language = language
        self._timeout = timeout

    def search(self, title: str, year: str | None) -> Movie | None:
        if not self._api_key:
            logger.error("TMDB_API_KEY non définie : impossible d'interroger l'API.")
            return None
        if not title:
            logger.warning("Titre vide après nettoyage, recherche ignorée.")
            return None

        params = {
            "api_key": self._api_key,
            "query": title,
            "language": self._language,
            "include_adult": "false",
        }
        if year:
            params["year"] = year

        try:
            resp = requests.get(_SEARCH_URL, params=params, timeout=self._timeout)
            resp.raise_for_status()
        except requests.RequestException as exc:
            logger.error("Erreur API TMDB pour '%s' : %s", title, exc)
            return None

        results = resp.json().get("results", [])
        if not results:
            logger.warning("Aucun résultat TMDB pour '%s' (%s).", title, year or "?")
            return None

        return self._to_movie(results[0], fallback_title=title)

    @staticmethod
    def _to_movie(data: dict, fallback_title: str) -> Movie:
        raw_date = data.get("release_date") or ""
        release_date = None
        if raw_date:
            try:
                release_date = datetime.strptime(raw_date, "%Y-%m-%d").date()
            except ValueError:
                pass
        return Movie(
            id=data["id"],
            name=data.get("title") or data.get("original_title") or fallback_title,
            release_date=release_date,
        )
