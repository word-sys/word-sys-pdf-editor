"""Regression tests for search context snippets, page-grouped match indexing, and direct index navigation."""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import fitz

from word_sys_pdf_editor.search_engine import (
    CONTEXT_SNIPPET_MAX_CHARS,
    DocumentSearchEngine,
    SearchEngine,
    SearchMatch,
)


class TestSearchContextSnippetsAndIndex(unittest.TestCase):
    """Verify context snippet extraction, page grouping, and direct match jumping in DocumentSearchEngine."""

    def test_search_match_extracts_line_context_and_preserves_casing(self):
        """Matches capture surrounding line context, preserve document casing, and truncate long lines with ellipses."""
        doc = fitz.open()
        page = doc.new_page(width=800, height=500)
        page.insert_text((40, 80), "Confidential Secret Report for Q4 Review", fontsize=12)
        long_prefix = "PrefixWordOne PrefixWordTwo PrefixWordThree PrefixWordFour PrefixWordFive"
        long_suffix = "SuffixWordOne SuffixWordTwo SuffixWordThree SuffixWordFour SuffixWordFive"
        page.insert_text((40, 120), f"{long_prefix} SecretToken {long_suffix}", fontsize=10)
        try:
            engine = DocumentSearchEngine(doc)
            self.assertIs(SearchEngine, DocumentSearchEngine)

            matches = engine.search(doc, "secret")
            self.assertEqual(len(matches), 2)

            m0 = matches[0]
            self.assertEqual(m0.page_index, 0)
            self.assertEqual(m0.match_index, 0)
            self.assertEqual(m0.matched_text, "Secret")
            self.assertIn("Confidential", m0.context_before)
            self.assertTrue(m0.context_before.endswith(" "))
            self.assertIn("Report", m0.context_after)
            self.assertTrue(m0.context_after.startswith(" "))
            self.assertIn("Confidential Secret Report", m0.snippet)

            # Long line is cleanly truncated with ellipses on both sides
            m1 = matches[1]
            self.assertEqual(m1.match_index, 1)
            self.assertEqual(m1.matched_text, "Secret")
            self.assertTrue(m1.context_before.startswith("…"))
            self.assertTrue(m1.context_after.endswith("…"))
            self.assertLessEqual(len(m1.context_before), CONTEXT_SNIPPET_MAX_CHARS + 4)
            self.assertLessEqual(len(m1.context_after), CONTEXT_SNIPPET_MAX_CHARS + 4)
        finally:
            doc.close()

    def test_duplicate_occurrences_on_same_line_get_distinct_context(self):
        """Two matches of the same word on the same line receive their own distinct left/right context."""
        doc = fitz.open()
        page = doc.new_page(width=600, height=400)
        page.insert_text((40, 80), "Alpha first target middle target last Omega", fontsize=12)
        try:
            engine = DocumentSearchEngine(doc)
            matches = engine.search(doc, "target")
            self.assertEqual(len(matches), 2)

            self.assertIn("first", matches[0].context_before)
            self.assertIn("middle", matches[0].context_after)
            self.assertIn("middle", matches[1].context_before)
            self.assertIn("last", matches[1].context_after)
        finally:
            doc.close()

    def test_accent_normalized_case_sensitive_and_whole_word_snippets(self):
        """Accent-normalized fallback, case-sensitive, and whole-word filters preserve exact document snippets."""
        doc = fitz.open()
        page = doc.new_page(width=600, height=400)
        page.insert_text((40, 80), "The cat sat near a category label", fontsize=12)
        page.insert_text((40, 120), "Keep Secret distinct from secret draft", fontsize=12)
        page.insert_text((40, 160), "Visiting Café terrace in morning", fontsize=12)
        try:
            engine = DocumentSearchEngine(doc)

            # Whole word skips "category" and captures "cat" with surrounding context
            ww_matches = engine.search(doc, "cat", whole_word=True)
            self.assertEqual(len(ww_matches), 1)
            self.assertEqual(ww_matches[0].matched_text, "cat")
            self.assertIn("The", ww_matches[0].context_before)
            self.assertIn("sat", ww_matches[0].context_after)

            # Case sensitive keeps only capitalized "Secret"
            cs_matches = engine.search(doc, "Secret", case_sensitive=True)
            self.assertEqual(len(cs_matches), 1)
            self.assertEqual(cs_matches[0].matched_text, "Secret")
            self.assertIn("Keep", cs_matches[0].context_before)
            self.assertIn("distinct", cs_matches[0].context_after)

            # Accent-insensitive search for "cafe" preserves original "Café"
            acc_matches = engine.search(doc, "cafe", case_sensitive=False)
            self.assertEqual(len(acc_matches), 1)
            self.assertEqual(acc_matches[0].matched_text, "Café")
            self.assertIn("Visiting", acc_matches[0].context_before)
            self.assertIn("terrace", acc_matches[0].context_after)
        finally:
            doc.close()

    def test_regex_and_pii_search_populate_distinct_line_context_snippets(self):
        """Regex and PII searches attach exact surrounding line context without losing duplicate token occurrences."""
        doc = fitz.open()
        page = doc.new_page(width=600, height=400)
        page.insert_text((40, 80), "Primary contact: alice@example.com for billing", fontsize=12)
        page.insert_text((40, 120), "Backup support: bob@example.org anytime", fontsize=12)
        page.insert_text((40, 160), "Start date 2026-05-01 confirmed", fontsize=12)
        page.insert_text((40, 200), "Renewal date 2026-05-01 scheduled", fontsize=12)
        try:
            engine = DocumentSearchEngine(doc)

            email_matches = engine.search_pii(doc, "email")
            self.assertEqual(len(email_matches), 2)
            self.assertEqual(email_matches[0].matched_text, "alice@example.com")
            self.assertIn("Primary contact:", email_matches[0].context_before)
            self.assertIn("billing", email_matches[0].context_after)
            self.assertEqual(email_matches[1].matched_text, "bob@example.org")
            self.assertIn("Backup support:", email_matches[1].context_before)
            self.assertIn("anytime", email_matches[1].context_after)

            # Repeated identical date token on two lines gets two distinct line snippets
            date_matches = engine.search_pii(doc, "date")
            self.assertEqual(len(date_matches), 2)
            self.assertIn("Start date", date_matches[0].context_before)
            self.assertIn("confirmed", date_matches[0].context_after)
            self.assertIn("Renewal date", date_matches[1].context_before)
            self.assertIn("scheduled", date_matches[1].context_after)
        finally:
            doc.close()

    def test_grouped_matches_and_set_current_index_and_external_mutation_sync(self):
        """get_grouped_matches(), get_matches_for_page(), and set_current_index() work cleanly across pages."""
        doc = fitz.open()
        texts = [
            "Page zero beacon one and beacon two",
            "Page one has nothing relevant",
            "Page two single beacon here",
            "Page three also unrelated",
            "Page four final beacon alpha and beacon beta",
        ]
        for t in texts:
            p = doc.new_page(width=600, height=400)
            p.insert_text((40, 80), t, fontsize=12)
        try:
            engine = DocumentSearchEngine(doc)
            matches = engine.search(doc, "beacon")
            self.assertEqual(len(matches), 5)
            self.assertEqual([m.match_index for m in matches], [0, 1, 2, 3, 4])

            grouped = engine.get_grouped_matches()
            self.assertEqual([p_idx for p_idx, _ in grouped], [0, 2, 4])
            self.assertEqual([len(ms) for _, ms in grouped], [2, 1, 2])
            self.assertEqual(len(engine.get_matches_for_page(0)), 2)
            self.assertEqual(len(engine.get_matches_for_page(1)), 0)
            self.assertEqual(len(engine.get_matches_for_page(4)), 2)

            # Direct jump via set_current_index
            jumped = engine.set_current_index(3)
            self.assertIs(jumped, matches[3])
            self.assertEqual(engine.current_index, 3)
            self.assertIs(engine.get_current_match(), matches[3])
            self.assertFalse(engine.last_wrapped)

            # Out-of-bounds and invalid indices return None without altering current_index
            self.assertIsNone(engine.set_current_index(-1))
            self.assertIsNone(engine.set_current_index(99))
            self.assertIsNone(engine.set_current_index("bad"))  # type: ignore[arg-type]
            self.assertEqual(engine.current_index, 3)

            # External replacement of engine.matches automatically refreshes grouped index
            custom_matches = [
                SearchMatch(page_index=3, bbox=(10, 10, 50, 20), text="X"),
                SearchMatch(page_index=1, bbox=(10, 20, 50, 30), text="Y"),
            ]
            engine.matches = custom_matches
            rebuilt_grouped = engine.get_grouped_matches()
            self.assertEqual([p_idx for p_idx, _ in rebuilt_grouped], [1, 3])
            self.assertEqual(custom_matches[0].match_index, 0)
            self.assertEqual(custom_matches[1].match_index, 1)
        finally:
            doc.close()

    def test_async_search_populates_snippets_indices_and_grouped_index(self):
        """start_async_search(sync=True) populates context snippets, match_index, and grouped page index."""
        doc = fitz.open()
        p0 = doc.new_page(width=500, height=400)
        p0.insert_text((40, 80), "Header Quantum Mechanics intro", fontsize=12)
        p1 = doc.new_page(width=500, height=400)
        p1.insert_text((40, 80), "Summary Quantum field notes", fontsize=12)
        try:
            engine = DocumentSearchEngine(doc)
            completed = []
            engine.start_async_search(
                doc=doc,
                query="quantum",
                chunk_size=1,
                on_complete=lambda ms: completed.extend(ms),
                sync=True,
            )
            self.assertEqual(len(completed), 2)
            self.assertEqual([m.match_index for m in completed], [0, 1])
            self.assertEqual(completed[0].matched_text, "Quantum")
            self.assertIn("Header", completed[0].context_before)
            self.assertIn("Mechanics", completed[0].context_after)
            grouped = engine.get_grouped_matches()
            self.assertEqual([p for p, _ in grouped], [0, 1])
        finally:
            doc.close()

    def test_search_page_avoids_redundant_text_reparse(self):
        """Non-matching pages skip word extraction and matching pages with multiple hits parse words only once."""
        doc = fitz.open()
        for idx in range(4):
            p = doc.new_page(width=500, height=400)
            if idx == 2:
                p.insert_text((40, 80), "One Needle here", fontsize=12)
                p.insert_text((40, 110), "Two Needle there", fontsize=12)
                p.insert_text((40, 140), "Three Needle everywhere", fontsize=12)
            else:
                p.insert_text((40, 80), f"Unrelated text on page {idx}", fontsize=12)
        try:
            get_text_calls = {i: 0 for i in range(4)}
            orig_get_text = fitz.Page.get_text

            def _counting_get_text(page_self, *args, **kwargs):
                get_text_calls[page_self.number] = get_text_calls.get(page_self.number, 0) + 1
                return orig_get_text(page_self, *args, **kwargs)

            engine = DocumentSearchEngine(doc)
            fitz.Page.get_text = _counting_get_text
            try:
                matches = engine.search(doc, "Needle", case_sensitive=True, whole_word=True)
            finally:
                fitz.Page.get_text = orig_get_text

            self.assertEqual(len(matches), 3)
            # Non-matching pages incur zero get_text calls
            self.assertEqual(get_text_calls[0], 0)
            self.assertEqual(get_text_calls[1], 0)
            self.assertEqual(get_text_calls[3], 0)
            # Page 2 has 3 matches + case_sensitive + whole_word, yet parses page words at most ONCE
            self.assertEqual(get_text_calls[2], 1)
        finally:
            doc.close()


if __name__ == "__main__":
    unittest.main()
