"""Compact contextual reader bar for E-Books and reflowable documents."""

from __future__ import annotations

from typing import Callable, Optional

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Gtk

from .ebook_engine import (
    EBOOK_MAX_FONT_SIZE,
    EBOOK_MIN_FONT_SIZE,
    VALID_EBOOK_FONT_FAMILIES,
    VALID_EBOOK_LINE_HEIGHTS,
    VALID_EBOOK_MARGIN_MODES,
    EbookMetadata,
    EbookReaderSettings,
)
from .i18n import _

READING_THEME_CODES = ("normal", "sepia", "night", "high_contrast")


class EbookReaderBar(Gtk.Box):
    """Contextual toolbar shown only when viewing an ebook or reader-converted document."""

    def __init__(
        self,
        on_settings_changed: Optional[Callable[[EbookReaderSettings], None]] = None,
        on_theme_changed: Optional[Callable[[str], None]] = None,
        on_convert_to_pdf: Optional[Callable[[], None]] = None,
    ):
        super().__init__(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.add_css_class("toolbar")
        self.set_margin_start(8)
        self.set_margin_end(8)
        self.set_margin_top(4)
        self.set_margin_bottom(4)
        self.set_visible(False)

        self._on_settings_changed = on_settings_changed
        self._on_theme_changed = on_theme_changed
        self._on_convert_to_pdf = on_convert_to_pdf
        self._syncing = False
        self._settings = EbookReaderSettings()

        # Format pill badge
        self.format_badge_label = Gtk.Label(label=_("ebook_reader_badge"))
        self.format_badge_label.add_css_class("caption")
        self.format_badge_label.add_css_class("dim-label")
        self.format_badge_label.set_valign(Gtk.Align.CENTER)
        self.format_badge_label.set_margin_end(4)
        self.append(self.format_badge_label)

        self.progress_label = Gtk.Label(label="")
        self.progress_label.add_css_class("caption")
        self.progress_label.add_css_class("dim-label")
        self.progress_label.add_css_class("numeric")
        self.progress_label.set_valign(Gtk.Align.CENTER)
        self.progress_label.set_margin_end(4)
        self.progress_label.set_visible(False)
        self.append(self.progress_label)

        # Reflow controls (hidden for fixed-layout formats like CBZ/XPS/SVG)
        self.reflow_controls_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.reflow_controls_box.set_valign(Gtk.Align.CENTER)

        self.font_dec_btn = Gtk.Button(label="A-")
        self.font_dec_btn.add_css_class("flat")
        self.font_dec_btn.set_tooltip_text(_("ebook_font_smaller_tip"))
        self.font_dec_btn.connect("clicked", lambda _b: self._step_font_size(-1.0))
        self.reflow_controls_box.append(self.font_dec_btn)

        self.font_size_label = Gtk.Label(label="13 pt")
        self.font_size_label.set_width_chars(5)
        self.font_size_label.add_css_class("numeric")
        self.font_size_label.set_valign(Gtk.Align.CENTER)
        self.reflow_controls_box.append(self.font_size_label)

        self.font_inc_btn = Gtk.Button(label="A+")
        self.font_inc_btn.add_css_class("flat")
        self.font_inc_btn.set_tooltip_text(_("ebook_font_larger_tip"))
        self.font_inc_btn.connect("clicked", lambda _b: self._step_font_size(1.0))
        self.reflow_controls_box.append(self.font_inc_btn)

        lh_labels = [f"{lh:g}x" for lh in VALID_EBOOK_LINE_HEIGHTS]
        self.line_height_dropdown = Gtk.DropDown.new_from_strings(lh_labels)
        self.line_height_dropdown.set_tooltip_text(_("ebook_line_spacing_tip"))
        self.line_height_dropdown.set_valign(Gtk.Align.CENTER)
        self.line_height_dropdown.connect("notify::selected", self._on_line_height_changed)
        self.reflow_controls_box.append(self.line_height_dropdown)

        margin_labels = [
            _("ebook_margin_compact"),
            _("ebook_margin_normal"),
            _("ebook_margin_wide"),
        ]
        self.margin_dropdown = Gtk.DropDown.new_from_strings(margin_labels)
        self.margin_dropdown.set_valign(Gtk.Align.CENTER)
        self.margin_dropdown.connect("notify::selected", self._on_margin_changed)
        self.reflow_controls_box.append(self.margin_dropdown)

        font_labels = [
            _("ebook_font_publisher"),
            _("ebook_font_serif"),
            _("ebook_font_sans"),
            _("ebook_font_mono"),
        ]
        self.font_family_dropdown = Gtk.DropDown.new_from_strings(font_labels)
        self.font_family_dropdown.set_valign(Gtk.Align.CENTER)
        self.font_family_dropdown.connect("notify::selected", self._on_font_family_changed)
        self.reflow_controls_box.append(self.font_family_dropdown)

        self.append(self.reflow_controls_box)

        # Reading theme switcher (synced with window reading_color_mode)
        theme_labels = [
            _("ebook_theme_normal"),
            _("ebook_theme_sepia"),
            _("reading_mode_night"),
            _("reading_mode_high_contrast"),
        ]
        self.theme_dropdown = Gtk.DropDown.new_from_strings(theme_labels)
        self.theme_dropdown.set_tooltip_text(_("ebook_theme_tip"))
        self.theme_dropdown.set_valign(Gtk.Align.CENTER)
        self.theme_dropdown.connect("notify::selected", self._on_theme_dropdown_changed)
        self.append(self.theme_dropdown)

        # Spacer
        spacer = Gtk.Box()
        spacer.set_hexpand(True)
        self.append(spacer)

        # Convert to PDF CTA
        self.convert_pdf_btn = Gtk.Button(label=_("ebook_convert_pdf_btn"))
        self.convert_pdf_btn.add_css_class("suggested-action")
        self.convert_pdf_btn.set_tooltip_text(_("ebook_convert_pdf_tip"))
        self.convert_pdf_btn.set_valign(Gtk.Align.CENTER)
        self.convert_pdf_btn.connect("clicked", self._on_convert_clicked)
        self.append(self.convert_pdf_btn)

    def update_reading_progress(self, page_index: int, page_count: int) -> None:
        """Update reading progress percentage badge (e.g. '34%')."""
        total = int(page_count or 0)
        if total <= 0:
            self.progress_label.set_text("")
            self.progress_label.set_visible(False)
            return
        clamped = max(0, min(total - 1, int(page_index or 0)))
        pct = 100 if total == 1 else int(round(((clamped + 1) / total) * 100))
        self.progress_label.set_text(f"{pct}%")
        self.progress_label.set_visible(True)

    def configure_for_ebook(
        self,
        ebook_meta: Optional[EbookMetadata],
        reading_mode: str = "normal",
        page_index: int = 0,
        page_count: int = 0,
    ) -> None:
        """Show and synchronize the reader bar for an active ebook session, or hide if None."""
        if ebook_meta is None:
            self.update_reading_progress(0, 0)
            self.set_visible(False)
            return
        self.format_badge_label.set_text(
            f"{_('ebook_reader_badge')} ({ebook_meta.source_format})"
        )
        self.reflow_controls_box.set_visible(bool(ebook_meta.is_reflowable))
        self.sync_settings(ebook_meta.reader_settings)
        self.sync_reading_mode(reading_mode)
        self.update_reading_progress(page_index, page_count)
        self.set_visible(True)

    def sync_settings(self, settings: EbookReaderSettings) -> None:
        """Synchronize typography and layout controls without emitting change callbacks."""
        self._syncing = True
        try:
            self._settings = EbookReaderSettings.from_dict(settings.to_dict())
            self.font_size_label.set_text(f"{self._settings.font_size:g} pt")
            self.font_dec_btn.set_sensitive(self._settings.font_size > EBOOK_MIN_FONT_SIZE)
            self.font_inc_btn.set_sensitive(self._settings.font_size < EBOOK_MAX_FONT_SIZE)

            # Nearest line height index
            closest_lh_idx = min(
                range(len(VALID_EBOOK_LINE_HEIGHTS)),
                key=lambda i: abs(VALID_EBOOK_LINE_HEIGHTS[i] - self._settings.line_height),
            )
            self.line_height_dropdown.set_selected(closest_lh_idx)

            if self._settings.margin_mode in VALID_EBOOK_MARGIN_MODES:
                self.margin_dropdown.set_selected(
                    VALID_EBOOK_MARGIN_MODES.index(self._settings.margin_mode)
                )
            if self._settings.font_family in VALID_EBOOK_FONT_FAMILIES:
                self.font_family_dropdown.set_selected(
                    VALID_EBOOK_FONT_FAMILIES.index(self._settings.font_family)
                )
        finally:
            self._syncing = False

    def sync_reading_mode(self, mode: str) -> None:
        """Synchronize theme dropdown with active reading_color_mode."""
        self._syncing = True
        try:
            low = str(mode or "normal").strip().lower()
            idx = READING_THEME_CODES.index(low) if low in READING_THEME_CODES else 0
            self.theme_dropdown.set_selected(idx)
        finally:
            self._syncing = False

    def set_busy(self, busy: bool) -> None:
        """Enable or disable controls during background reflow."""
        self.reflow_controls_box.set_sensitive(not busy)
        self.convert_pdf_btn.set_sensitive(not busy)

    def get_settings(self) -> EbookReaderSettings:
        return EbookReaderSettings.from_dict(self._settings.to_dict())

    def _emit_settings_changed(self) -> None:
        if self._on_settings_changed and callable(self._on_settings_changed):
            self._on_settings_changed(self.get_settings())

    def _step_font_size(self, delta: float) -> None:
        if self._syncing:
            return
        new_size = max(EBOOK_MIN_FONT_SIZE, min(EBOOK_MAX_FONT_SIZE, self._settings.font_size + delta))
        if abs(new_size - self._settings.font_size) < 1e-6:
            return
        self._settings.font_size = new_size
        self.sync_settings(self._settings)
        self._emit_settings_changed()

    def _on_line_height_changed(self, dropdown: Gtk.DropDown, _pspec) -> None:
        if self._syncing:
            return
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(VALID_EBOOK_LINE_HEIGHTS):
            self._settings.line_height = VALID_EBOOK_LINE_HEIGHTS[idx]
            self._emit_settings_changed()

    def _on_margin_changed(self, dropdown: Gtk.DropDown, _pspec) -> None:
        if self._syncing:
            return
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(VALID_EBOOK_MARGIN_MODES):
            self._settings.margin_mode = VALID_EBOOK_MARGIN_MODES[idx]
            self._emit_settings_changed()

    def _on_font_family_changed(self, dropdown: Gtk.DropDown, _pspec) -> None:
        if self._syncing:
            return
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(VALID_EBOOK_FONT_FAMILIES):
            self._settings.font_family = VALID_EBOOK_FONT_FAMILIES[idx]
            self._emit_settings_changed()

    def _on_theme_dropdown_changed(self, dropdown: Gtk.DropDown, _pspec) -> None:
        if self._syncing:
            return
        idx = int(dropdown.get_selected())
        if 0 <= idx < len(READING_THEME_CODES):
            if self._on_theme_changed and callable(self._on_theme_changed):
                self._on_theme_changed(READING_THEME_CODES[idx])

    def _on_convert_clicked(self, _button: Gtk.Button) -> None:
        if self._on_convert_to_pdf and callable(self._on_convert_to_pdf):
            self._on_convert_to_pdf()
