"""Regression tests for bundled hicolor symbolic fallback icons and host theme priority."""

import glob
import os
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk

from word_sys_pdf_editor import utils


def _collect_referenced_icon_names() -> set[str]:
    """Collect every *-symbolic and explicit icon name referenced in package Python sources."""
    pkg_dir = Path(__file__).resolve().parent.parent / "word_sys_pdf_editor"
    names: set[str] = set()
    sym_pat = re.compile(r"['\"]([a-z0-9][a-z0-9\-]+-symbolic)['\"]")
    explicit_pat = re.compile(
        r"(?:new_from_icon_name|set_icon_name|set_default_icon_name|icon_name\s*=)\s*\(?\s*['\"]([^'\"]+)['\"]"
    )
    for py_path in sorted(glob.glob(str(pkg_dir / "*.py"))):
        text = Path(py_path).read_text(encoding="utf-8", errors="ignore")
        for m in sym_pat.finditer(text):
            names.add(m.group(1))
        for m in explicit_pat.finditer(text):
            val = m.group(1).strip()
            if val and not val.startswith("{"):
                names.add(val)
    return names


class TestBundledIconThemeFallbacks(unittest.TestCase):
    """Verify bundled hicolor fallback icons cover all UI icons while respecting host themes."""

    @classmethod
    def setUpClass(cls):
        Gtk.init()
        cls.icons_dir = Path(__file__).resolve().parent.parent / "word_sys_pdf_editor" / "icons"
        cls.actions_dir = cls.icons_dir / "hicolor" / "scalable" / "actions"

    def test_all_referenced_icons_resolve_in_isolated_hicolor_tango_and_adwaita(self):
        """Every referenced icon resolves in isolated search paths across hicolor, Tango, and Adwaita."""
        referenced = _collect_referenced_icon_names()
        self.assertGreaterEqual(len(referenced), 100)

        for theme_name in ("hicolor", "Tango", "Adwaita"):
            theme = Gtk.IconTheme.new()
            theme.set_search_path([str(self.icons_dir)])
            theme.set_theme_name(theme_name)

            missing = []
            for icon_name in sorted(referenced):
                if not theme.has_icon(icon_name):
                    missing.append(icon_name)
                    continue
                paintable = theme.lookup_icon(
                    icon_name, None, 16, 1, Gtk.TextDirection.LTR, 0
                )
                self.assertIsNotNone(paintable, f"lookup_icon returned None for {icon_name} ({theme_name})")

            self.assertEqual(missing, [], f"Missing icons under isolated theme '{theme_name}': {missing}")

    def test_host_theme_icon_takes_priority_over_bundled_hicolor_fallback(self):
        """Host theme icons take precedence over bundled hicolor SVGs, which only act as fallback."""
        host_svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16">'
            '<circle cx="8" cy="8" r="6" fill="#2e3436"/></svg>\n'
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            host_root = Path(tmpdir)
            theme_root = host_root / "MockHostTheme"
            act_dir = theme_root / "scalable" / "actions"
            act_dir.mkdir(parents=True)
            (theme_root / "index.theme").write_text(
                "[Icon Theme]\n"
                "Name=MockHostTheme\n"
                "Directories=scalable/actions\n\n"
                "[scalable/actions]\n"
                "Size=16\n"
                "MinSize=8\n"
                "MaxSize=512\n"
                "Context=Actions\n"
                "Type=Scalable\n",
                encoding="utf-8",
            )
            custom_host_icon = act_dir / "document-edit-symbolic.svg"
            custom_host_icon.write_text(host_svg, encoding="utf-8")

            theme = Gtk.IconTheme.new()
            theme.set_search_path([str(host_root), str(self.icons_dir)])
            theme.set_theme_name("MockHostTheme")

            # Host icon wins over bundled fallback
            host_paintable = theme.lookup_icon("document-edit-symbolic", None, 16, 1, Gtk.TextDirection.LTR, 0)
            self.assertIsNotNone(host_paintable)
            self.assertEqual(Path(host_paintable.get_file().get_path()).resolve(), custom_host_icon.resolve())

            # Icon absent in host theme falls back cleanly to bundled hicolor SVG
            fb_paintable = theme.lookup_icon("image-crop-symbolic", None, 16, 1, Gtk.TextDirection.LTR, 0)
            self.assertIsNotNone(fb_paintable)
            expected_fb = (self.actions_dir / "image-crop-symbolic.svg").resolve()
            self.assertEqual(Path(fb_paintable.get_file().get_path()).resolve(), expected_fb)

    def test_bundled_symbolic_svgs_are_regular_valid_xml_files(self):
        """Every bundled SVG in icons/hicolor/scalable/actions is a regular non-symlink valid SVG file."""
        svgs = sorted(self.actions_dir.glob("*-symbolic.svg"))
        self.assertGreaterEqual(len(svgs), 100)
        for svg_path in svgs:
            self.assertFalse(svg_path.is_symlink(), f"Symlink not allowed in bundled icons: {svg_path}")
            self.assertTrue(svg_path.is_file(), f"Not a regular file: {svg_path}")
            root = ET.parse(svg_path).getroot()
            self.assertTrue(root.tag.endswith("svg"), f"Invalid SVG root tag in {svg_path}: {root.tag}")

    def test_register_bundled_icon_theme_path_is_idempotent_and_preserves_host_theme(self):
        """register_bundled_icon_theme_path registers icons/ once without altering host gtk-icon-theme-name."""
        settings = Gtk.Settings.get_default()
        before_theme = settings.get_property("gtk-icon-theme-name") if settings is not None else None

        res1 = utils.register_bundled_icon_theme_path()
        res2 = utils.register_bundled_icon_theme_path()
        self.assertIsNotNone(res1)
        self.assertEqual(res1, res2)

        from gi.repository import Gdk

        display = Gdk.Display.get_default()
        self.assertIsNotNone(display)
        theme = Gtk.IconTheme.get_for_display(display)
        search_paths = list(theme.get_search_path() or ())
        self.assertEqual(search_paths.count(res1), 1)
        self.assertTrue(theme.has_icon("image-crop-symbolic"))
        self.assertTrue(theme.has_icon("marker-symbolic"))
        self.assertTrue(theme.has_icon("straighten-symbolic"))
        self.assertTrue(theme.has_icon("tag-symbolic"))
        self.assertTrue(theme.has_icon("application-pdf-symbolic"))
        self.assertTrue(theme.has_icon("f-pv1"))

        if settings is not None:
            after_theme = settings.get_property("gtk-icon-theme-name")
            self.assertEqual(after_theme, before_theme)


if __name__ == "__main__":
    unittest.main()
