"""Test that filling a character produces a valid PDF with correct field values."""
import os
import tempfile
import pytest
from pypdf import PdfReader
from models import Character, AbilityScores, Weapon, SpellSlots
from pdf_filler import fill_character_sheet


def _make_test_character():
    return Character(
        name="Test Hero",
        class_level="Fighter 3",
        background="Soldier",
        player_name="Tester",
        race="Dwarf",
        alignment="Lawful Neutral",
        xp="900",
        abilities=AbilityScores(strength=16, dexterity=12, constitution=14,
                                intelligence=10, wisdom=13, charisma=8),
        proficiency_bonus=2,
        save_prof_str=True, save_prof_con=True,
        prof_athletics=True, prof_intimidation=True, prof_perception=True,
        ac="18", speed="25 ft", hp_max="28", hp_current="28",
        hit_dice_total="3d10", hit_dice="3d10",
        weapons=[
            Weapon("Battleaxe", "+5", "1d8+3 slashing"),
            Weapon("Handaxe", "+5", "1d6+3 slashing"),
            Weapon(),
        ],
        equipment="Chain mail\nShield\nHandaxes (2)",
        personality_traits="I face problems head-on.",
        ideals="Responsibility.",
        bonds="My unit is my family.",
        flaws="I obey the law even when it hurts.",
        features_traits="Second Wind\nAction Surge\nImproved Critical",
        proficiencies_languages="Common, Dwarvish",
        gp="50",
        age="85", height="4'5\"", weight="160 lbs",
        eyes="Brown", skin="Tan", hair="Black",
        backstory="A veteran soldier.",
        spellcasting_class="", spellcasting_ability="",
        spell_save_dc="", spell_attack_bonus="",
        spell_slots={i: SpellSlots() for i in range(1, 10)},
    )


@pytest.fixture
def filled_pdf_path():
    char = _make_test_character()
    with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
        path = tmp.name
    fill_character_sheet(char, path)
    yield path
    os.unlink(path)


@pytest.fixture
def filled_fields(filled_pdf_path):
    reader = PdfReader(filled_pdf_path)
    fields = reader.get_fields() or {}
    # Build stripped lookup for convenience
    result = {}
    for name, field in fields.items():
        val = field.get("/V", "")
        result[name.strip()] = str(val) if val else ""
    return result


def _is_checked(fields_raw, field_name):
    reader_fields = fields_raw
    f = reader_fields.get(field_name, {})
    v = f.get("/V", "")
    return v not in (None, "", "/Off", "Off")


class TestPdfGeneration:
    def test_output_is_valid_pdf(self, filled_pdf_path):
        reader = PdfReader(filled_pdf_path)
        assert len(reader.pages) == 3

    def test_basic_info(self, filled_fields):
        assert filled_fields["CharacterName"] == "Test Hero"
        assert filled_fields["ClassLevel"] == "Fighter 3"
        assert filled_fields["Background"] == "Soldier"
        assert filled_fields["PlayerName"] == "Tester"
        assert filled_fields["Race"] == "Dwarf"
        assert filled_fields["Alignment"] == "Lawful Neutral"
        assert filled_fields["XP"] == "900"

    def test_ability_scores(self, filled_fields):
        assert filled_fields["STR"] == "16"
        assert filled_fields["STRmod"] == "+3"
        assert filled_fields["DEX"] == "12"
        assert filled_fields["DEXmod"] == "+1"
        assert filled_fields["CON"] == "14"
        assert filled_fields["CONmod"] == "+2"   # (14-10)//2 = 2
        assert filled_fields["CHA"] == "8"
        assert filled_fields["CHamod"] == "-1"

    def test_saving_throws(self, filled_fields):
        assert filled_fields["ST Strength"] == "+5"      # +3 mod + 2 prof
        assert filled_fields["ST Constitution"] == "+4"   # +2 mod + 2 prof
        assert filled_fields["ST Dexterity"] == "+1"      # +1 mod, not proficient

    def test_skills(self, filled_fields):
        assert filled_fields["Athletics"] == "+5"       # +3 str + 2 prof
        assert filled_fields["Intimidation"] == "+1"    # -1 cha + 2 prof
        assert filled_fields["Perception"] == "+3"      # +1 wis + 2 prof
        assert filled_fields["Arcana"] == "+0"          # +0 int, no prof

    def test_passive_perception(self, filled_fields):
        # 10 + wis mod(1) + prof(2) = 13
        assert filled_fields["Passive"] == "13"

    def test_combat(self, filled_fields):
        assert filled_fields["AC"] == "18"
        assert filled_fields["Speed"] == "25 ft"
        assert filled_fields["HPMax"] == "28"

    def test_weapons(self, filled_fields):
        assert filled_fields["Wpn Name"] == "Battleaxe"
        assert filled_fields["Wpn1 AtkBonus"] == "+5"
        assert filled_fields["Wpn1 Damage"] == "1d8+3 slashing"
        assert filled_fields["Wpn Name 2"] == "Handaxe"
        assert filled_fields["Wpn2 AtkBonus"] == "+5"
        assert filled_fields["Wpn2 Damage"] == "1d6+3 slashing"

    def test_page2_backstory(self, filled_fields):
        assert filled_fields["CharacterName 2"] == "Test Hero"
        assert filled_fields["Age"] == "85"
        assert filled_fields["Backstory"] == "A veteran soldier."

    def test_equipment(self, filled_fields):
        assert "Chain mail" in filled_fields["Equipment"]


class TestNoneAbilityScores:
    def test_none_scores_produce_empty_fields(self):
        char = Character(
            name="Blank",
            abilities=AbilityScores(),  # all None
            proficiency_bonus=2,
            weapons=[Weapon(), Weapon(), Weapon()],
            spell_slots={i: SpellSlots() for i in range(1, 10)},
        )
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            path = tmp.name
        try:
            fill_character_sheet(char, path)
            reader = PdfReader(path)
            fields = reader.get_fields() or {}
            # STR should be empty
            str_val = fields.get("STR", {}).get("/V", "")
            assert str_val in ("", None)
        finally:
            os.unlink(path)