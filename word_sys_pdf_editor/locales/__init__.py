"""On-demand localization loader package for all supported languages."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

_LOCALES_DIR = Path(__file__).resolve().parent

_NAME_TO_CODE = {
    "STRINGS_EN": "en",
    "STRINGS_TR": "tr",
    "STRINGS_FR": "fr",
    "STRINGS_DE": "de",
    "STRINGS_ES": "es",
    "STRINGS_IT": "it",
    "STRINGS_RU": "ru",
    "STRINGS_JA": "ja",
    "STRINGS_ZH": "zh",
    "STRINGS_KO": "ko",
    "STRINGS_PT_BR": "pt_BR",
    "STRINGS_PL": "pl",
    "STRINGS_UK": "uk",
    "STRINGS_NL": "nl",
    "STRINGS_CS": "cs",
    "STRINGS_ID": "id",
    "STRINGS_VI": "vi",
    "STRINGS_HI": "hi",
    "STRINGS_ZH_TW": "zh_TW",
    "STRINGS_AR": "ar",
}

_CANONICAL_CODES: Dict[str, str] = {
    code.lower(): code for code in _NAME_TO_CODE.values()
}
_CANONICAL_CODES["pt-br"] = "pt_BR"
_CANONICAL_CODES["pt"] = "pt_BR"
_CANONICAL_CODES["zh-tw"] = "zh_TW"
_CANONICAL_CODES["zh-hant"] = "zh_TW"
_CANONICAL_CODES["zh-hk"] = "zh_TW"
_CANONICAL_CODES["zh_hk"] = "zh_TW"

_CACHE: Dict[str, Dict[str, Any]] = {}


def _canonical_code(lang_code: str) -> str:
    raw = str(lang_code or "en").strip()
    low = raw.lower()
    return _CANONICAL_CODES.get(low, _CANONICAL_CODES.get(low.replace("-", "_"), low))


def load_locale(lang_code: str) -> Dict[str, Any]:
    """Load and cache the locale table for `lang_code` from its JSON file."""
    code = _canonical_code(lang_code)
    cached = _CACHE.get(code)
    if cached is not None:
        return cached
    path = _LOCALES_DIR / f"{code}.json"
    if not path.is_file():
        raise KeyError(f"Unknown locale code: {code}")
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    _CACHE[code] = data
    return data


def is_locale_loaded(lang_code: str) -> bool:
    """Return True if `lang_code` has been loaded into memory."""
    return _canonical_code(lang_code) in _CACHE


def loaded_locales() -> set[str]:
    """Return the set of locale codes currently loaded in memory."""
    return set(_CACHE.keys())


def __getattr__(name: str) -> Any:
    code = _NAME_TO_CODE.get(name)
    if code is not None:
        return load_locale(code)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(list(globals().keys()) + list(_NAME_TO_CODE.keys()))
