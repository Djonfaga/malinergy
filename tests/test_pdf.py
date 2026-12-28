"""Le PDF : le découpage du Markdown, puis la mise en page quand reportlab est là."""

import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

from malinergy import Donnees, pdf
from malinergy.report import rediger

HAS_REPORTLAB = find_spec("reportlab") is not None
HAS_FONTS = pdf._font_dir() is not None


class MarkdownParsingTests(unittest.TestCase):
    """Le découpage du Markdown ne dépend d'aucune bibliothèque externe."""

    def test_headings_are_levelled(self):
        blocks = list(pdf._blocks("# Titre\n\n## Section\n\n### Sous-section\n"))
        self.assertEqual([kind for kind, _ in blocks], ["h1", "h2", "h3"])

    def test_table_is_parsed_with_header_and_rows(self):
        markdown = "| a | b |\n|---|---|\n| 1 | 2 |\n| 3 | 4 |\n"
        (kind, (header, rows)), = list(pdf._blocks(markdown))
        self.assertEqual(kind, "table")
        self.assertEqual(header, ["a", "b"])
        self.assertEqual(rows, [["1", "2"], ["3", "4"]])

    def test_bullets_and_numbers_are_distinguished(self):
        blocks = dict(list(pdf._blocks("- un\n- deux\n\n1. a\n2. b\n")))
        self.assertIn("bullets", blocks)
        self.assertIn("numbers", blocks)
        self.assertEqual(blocks["numbers"], ["a", "b"])

    def test_paragraph_lines_are_joined(self):
        (kind, text), = list(pdf._blocks("une phrase\ncoupée en deux\n"))
        self.assertEqual(kind, "para")
        self.assertEqual(text, "une phrase coupée en deux")

    def test_blockquote_is_captured(self):
        (kind, text), = list(pdf._blocks("> une citation\n> sur deux lignes\n"))
        self.assertEqual(kind, "quote")
        self.assertEqual(text, "une citation sur deux lignes")

    def test_inline_markup_is_converted(self):
        self.assertIn("<b>gras</b>", pdf._inline("**gras**"))
        self.assertIn("Malinergy-Mono", pdf._inline("`code`"))

    def test_angle_brackets_are_escaped_before_markup(self):
        # Sans échappement, un chevron dans les données casserait le balisage.
        self.assertIn("&lt;", pdf._inline("a < b"))
        self.assertNotIn("<b", pdf._inline("a < b"))

    def test_separator_detection(self):
        self.assertTrue(pdf._is_separator("|---|---|"))
        self.assertTrue(pdf._is_separator("|:--|--:|"))
        self.assertFalse(pdf._is_separator("| a | b |"))


    def test_a_link_can_be_clicked(self):
        self.assertIn('<a href="https://example.org"', pdf._inline("[site](https://example.org)"))

    def test_column_widths_fill_the_page(self):
        widths = pdf._column_widths([["Nom", "MW"], ["Une centrale au nom assez long", "1 842,7"]], 480)
        self.assertAlmostEqual(sum(widths), 480)
        self.assertGreater(widths[0], widths[1])


@unittest.skipUnless(HAS_REPORTLAB and HAS_FONTS, "reportlab ou les polices DejaVu manquent")
class RenderTests(unittest.TestCase):
    def test_the_document_is_rendered(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "profond" / "dossier" / "chiffres.pdf"
            self.assertEqual(pdf.build(rediger(Donnees()), target), target)
            self.assertGreater(target.stat().st_size, 20_000)
            self.assertEqual(target.read_bytes()[:5], b"%PDF-")

    def test_the_same_data_give_the_same_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            first, second = (pdf.build("# Titre\n\nÉté, œuvre.\n", Path(tmp) / n) for n in ("a.pdf", "b.pdf"))
            self.assertEqual(first.read_bytes(), second.read_bytes())


if __name__ == "__main__":
    unittest.main()
