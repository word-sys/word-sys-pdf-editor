import json
import os
from pathlib import Path

from . import locales as _locales_pkg

_CONFIG_HOME = Path(os.environ.get("XDG_CONFIG_HOME") or (Path.home() / ".config"))
_CONFIG_DIR = _CONFIG_HOME / "word-sys-pdf-editor"
_CONFIG_FILE = _CONFIG_DIR / "settings.json"

SUPPORTED_LANGUAGES = [
    ("en", "English"),
    ("tr", "Türkçe"),
    ("fr", "Français"),
    ("de", "Deutsch"),
    ("es", "Español"),
    ("it", "Italiano"),
    ("ru", "Русский"),
    ("ja", "日本語"),
    ("zh", "简体中文"),
    ("zh_TW", "繁體中文"),
    ("ko", "한국어"),
    ("pt_BR", "Português (Brasil)"),
    ("pl", "Polski"),
    ("uk", "Українська"),
    ("nl", "Nederlands"),
    ("cs", "Čeština"),
    ("id", "Bahasa Indonesia"),
    ("vi", "Tiếng Việt"),
    ("hi", "हिन्दी"),
    ("ar", "العربية"),
]

RTL_LANGUAGE_CODES: frozenset[str] = frozenset({"ar", "fa", "he", "iw", "ur"})

_UNLOADED = object()


class _LazyLocaleMap(dict):
    """Mapping of language codes to translation tables loaded lazily from JSON files."""

    def _ensure(self, key: str):
        val = dict.__getitem__(self, key)
        if val is _UNLOADED:
            val = _locales_pkg.load_locale(key)
            dict.__setitem__(self, key, val)
        return val

    def __getitem__(self, key: str):
        if not dict.__contains__(self, key):
            raise KeyError(key)
        return self._ensure(key)

    def get(self, key: str, default=None):
        if dict.__contains__(self, key):
            return self._ensure(key)
        return default

    def items(self):
        return [(k, self._ensure(k)) for k in dict.keys(self)]

    def values(self):
        return [self._ensure(k) for k in dict.keys(self)]

    def copy(self):
        return {k: self._ensure(k) for k in dict.keys(self)}


_STRINGS = _LazyLocaleMap((code, _UNLOADED) for code, _label in SUPPORTED_LANGUAGES)
# Always preload English as fallback table; load non-English locales only when used.
dict.__setitem__(_STRINGS, "en", _locales_pkg.load_locale("en"))


def get_loaded_locale_codes() -> set[str]:
    """Return the set of locale codes currently loaded into memory."""
    return _locales_pkg.loaded_locales()


def get_supported_languages():
    return SUPPORTED_LANGUAGES


def _normalize_lang_code(raw: str | None) -> str | None:
    if not raw:
        return None
    cleaned = str(raw).strip()
    cleaned = cleaned.split(".")[0].split("@")[0]
    parts = cleaned.replace("-", "_").split("_")
    code = parts[0].lower()
    rest = [p.lower() for p in parts[1:] if p]
    if code == "pt":
        return "pt_BR"
    if code == "zh":
        if any(tok in ("tw", "hk", "mo", "hant") for tok in rest):
            return "zh_TW"
        return "zh"
    if len(code) == 2 and code.isalpha():
        return code
    return None


def _detect_system_language() -> str:
    try:
        from gi.repository import GLib
        for name in GLib.get_language_names():
            code = _normalize_lang_code(name)
            if code and code in _STRINGS:
                return code
    except Exception:
        pass

    for env_var in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
        val = os.environ.get(env_var)
        if not val:
            continue
        for part in val.split(":"):
            code = _normalize_lang_code(part)
            if code and code in _STRINGS:
                return code

    return "en"


def detect_system_language() -> str:
    return _detect_system_language()


def _load_settings() -> dict:
    try:
        if _CONFIG_FILE.exists():
            with open(_CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def _save_settings(data: dict):
    try:
        _CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        tmp_file = _CONFIG_DIR / f".settings.json.tmp.{os.getpid()}"
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_file, _CONFIG_FILE)
    except Exception as e:
        print(f"Warning: Could not save settings: {e}")


_settings = _load_settings()
_saved_lang = _settings.get("language")
if _saved_lang and _saved_lang in _STRINGS:
    _active_lang: str = _saved_lang
else:
    _active_lang: str = _detect_system_language()


def get_setting(key: str, default=None):
    if key in _settings:
        return _settings[key]
    if key == "confirm_delete" and "confirm_delete_objects" in _settings:
        return _settings["confirm_delete_objects"]
    if key == "confirm_delete_objects" and "confirm_delete" in _settings:
        return _settings["confirm_delete"]
    if key == "continuous_scroll" and "view_mode" in _settings:
        return _settings["view_mode"] == "continuous"
    if key == "is_eco_mode" and "eco_mode" in _settings:
        return _settings["eco_mode"]
    if key == "eco_mode" and "is_eco_mode" in _settings:
        return _settings["is_eco_mode"]
    return default


def set_setting(key: str, value):
    _settings[key] = value
    if key == "confirm_delete":
        _settings["confirm_delete_objects"] = bool(value)
    elif key == "confirm_delete_objects":
        _settings["confirm_delete"] = bool(value)
    elif key == "continuous_scroll":
        _settings["view_mode"] = "continuous" if bool(value) else "single"
    elif key == "view_mode":
        _settings["continuous_scroll"] = (value == "continuous")
    elif key == "is_eco_mode":
        _settings["eco_mode"] = None if value is None else bool(value)
    elif key == "eco_mode":
        _settings["is_eco_mode"] = None if value is None else bool(value)
    _save_settings(_settings)
    try:
        from . import settings_manager
        if settings_manager._default_manager is not None:
            settings_manager._default_manager._notify_listeners(key, value)
    except Exception:
        pass


def get_language() -> str:
    return _active_lang


get_current_locale = get_language


def is_rtl_language(lang: str | None = None) -> bool:
    """Return True if `lang` (or the active UI language) uses right-to-left layout."""
    code = _normalize_lang_code(lang if lang is not None else _active_lang) or str(lang or _active_lang).lower()
    return code in RTL_LANGUAGE_CODES


def apply_gtk_text_direction(lang: str | None = None) -> bool:
    """Apply GTK4 default widget direction (RTL/LTR) matching `lang` and return whether RTL is active."""
    rtl = is_rtl_language(lang)
    try:
        import gi

        gi.require_version("Gtk", "4.0")
        from gi.repository import Gtk

        Gtk.Widget.set_default_direction(Gtk.TextDirection.RTL if rtl else Gtk.TextDirection.LTR)
    except Exception:
        pass
    return rtl


def set_language(lang: str, restart: bool = True):
    global _active_lang
    if lang not in _STRINGS:
        norm = _normalize_lang_code(lang)
        lang = norm if (norm and norm in _STRINGS) else "en"
    _active_lang = lang
    _settings["language"] = lang
    _save_settings(_settings)
    if restart:
        import sys
        os.execv(sys.executable, [sys.executable] + sys.argv)
    else:
        apply_gtk_text_direction(_active_lang)


def _(key: str, *args) -> str:
    table = _STRINGS.get(_active_lang) or _STRINGS["en"]
    text = table.get(key, _STRINGS["en"].get(key, key))
    if args:
        try:
            return text.format(*args)
        except Exception:
            return text
    return text
