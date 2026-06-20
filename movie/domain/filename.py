from __future__ import annotations

import re

_JUNK_PATTERN = re.compile(
    r"\b("
    r"2160p|1080p|720p|480p|4k|uhd|"
    r"bluray|blu-ray|brrip|bdrip|dvdrip|webrip|web-?dl|hdrip|hdtv|remux|"
    r"x264|x265|h\.?264|h\.?265|hevc|xvid|divx|"
    r"aac|ac3|dts|ddp?5\.?1|truehd|atmos|"
    r"multi|truefrench|french|vostfr|vff|vof|vo|subfrench|english"
    r")\b",
    re.IGNORECASE,
)

_YEAR_PATTERN = re.compile(r"(19\d{2}|20\d{2})")


def parse_filename(stem: str) -> tuple[str, str | None]:
    """
    Extrait un titre exploitable et une année probable depuis un nom de fichier.

    Exemples :
      'Fast.and.Furious.2001.1080p.BluRay.x264'  -> ('Fast and Furious', '2001')
      'Inception (2010) [4K]'                     -> ('Inception', '2010')
      'Le.Roi.Lion.2019.MULTi.VFF'                -> ('Le Roi Lion', '2019')
    """
    text = re.sub(r"[._]", " ", stem)

    year = None
    match = _YEAR_PATTERN.search(text)
    if match:
        year = match.group(1)
        text = text[: match.start()]

    text = re.sub(r"[\[\](){}]", " ", text)
    text = _JUNK_PATTERN.sub(" ", text)
    title = re.sub(r"\s+", " ", text).strip(" -_")
    return title, year


def sanitize_name(name: str) -> str:
    cleaned = re.sub(r'[<>:"/\\|?*\x00]', "", name)
    return re.sub(r"\s+", " ", cleaned).strip()
