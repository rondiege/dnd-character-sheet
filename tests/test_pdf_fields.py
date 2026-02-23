"""Verify all field names used in code actually exist in the PDF template."""
import re
import pytest
from pypdf import PdfReader
from pdf_filler import TEMPLATE_PATH


@pytest.fixture(scope="module")
def pdf_field_names():
    reader = PdfReader(str(TEMPLATE_PATH))
    return set(reader.get_fields().keys())


def _extract_code_field_names():
    with open("pdf_filler.py") as f:
        content = f.read()
    return set(re.findall(r'data\["([^"]+)"\]', content))


class TestPdfFieldMapping:
    def test_all_code_fields_exist_in_pdf(self, pdf_field_names):
        used = _extract_code_field_names()
        missing = used - pdf_field_names
        assert missing == set(), f"Fields in code but not in PDF: {missing}"

    def test_no_unintended_trailing_spaces(self, pdf_field_names):
        """Document which fields have trailing spaces so we catch new ones."""
        known_trailing = {
            "Race ", "DEXmod ", "Deception ", "History ", "Investigation ",
            "Perception ", "PersonalityTraits ", "Stealth ",
            "Wpn2 AtkBonus ", "Wpn2 Damage ", "Wpn3 AtkBonus  ", "Wpn3 Damage ",
        }
        actual_trailing = {n for n in pdf_field_names if n != n.strip()}
        assert actual_trailing == known_trailing, (
            f"Trailing space fields changed! New: {actual_trailing - known_trailing}, "
            f"Removed: {known_trailing - actual_trailing}"
        )

    def test_template_has_3_pages(self):
        reader = PdfReader(str(TEMPLATE_PATH))
        assert len(reader.pages) == 3