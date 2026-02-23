"""Test save/load round-trips for both JSON and PDF formats."""
import os
import tempfile
import pytest
from models import Character, AbilityScores, Weapon, SpellSlots
from pdf_filler import fill_character_sheet
from character_io import character_to_json, character_from_json, character_from_pdf


def _make_full_character():
    return Character(
        name="Round Trip Hero",
        class_level="Wizard 7",
        background="Sage",
        player_name="Tester",
        race="High Elf",
        alignment="Chaotic Good",
        xp="23000",
        abilities=AbilityScores(strength=8, dexterity=14, constitution=12,
                                intelligence=18, wisdom=13, charisma=10),
        proficiency_bonus=3,
        save_prof_int=True, save_prof_wis=True,
        prof_arcana=True, prof_history=True, prof_investigation=True,
        ac="12", initiative="+2", speed="30 ft",
        hp_max="38", hp_current="30", hp_temp="5",
        hit_dice_total="7d6", hit_dice="5d6",
        weapons=[
            Weapon("Dagger", "+5", "1d4+2 piercing"),
            Weapon("Staff", "+1", "1d6-1 bludgeoning"),
            Weapon(),
        ],
        attacks_spellcasting="Fire Bolt +7, 2d10",
        equipment="Spellbook\nComponent pouch",
        personality_traits="Always reading.",
        ideals="Knowledge above all.",
        bonds="My spellbook.",
        flaws="Absent-minded.",
        features_traits="Arcane Recovery\nPortent",
        proficiencies_languages="Common, Elvish, Draconic",
        cp="5", sp="20", ep="", gp="80", pp="2",
        age="120", height="5'10\"", weight="130 lbs",
        eyes="Green", skin="Pale", hair="Silver",
        backstory="A scholar who seeks forbidden knowledge.",
        allies="The Arcane Order",
        faction_name="Arcane Order",
        additional_features="Darkvision 60ft",
        treasure="Wand of Magic Missiles",
        spellcasting_class="Wizard",
        spellcasting_ability="INT",
        spell_save_dc="15",
        spell_attack_bonus="+7",
        cantrips=["Fire Bolt", "Mage Hand", "Prestidigitation"],
        spells_1=[("Shield", True), ("Magic Missile", True), ("Detect Magic", False)],
        spells_2=[("Misty Step", True), ("Scorching Ray", True)],
        spells_3=[("Fireball", True), ("Counterspell", True)],
        spells_4=[("Greater Invisibility", True)],
        spells_5=[], spells_6=[], spells_7=[], spells_8=[], spells_9=[],
        spell_slots={
            1: SpellSlots(total=4, remaining=2),
            2: SpellSlots(total=3, remaining=3),
            3: SpellSlots(total=3, remaining=1),
            4: SpellSlots(total=1, remaining=1),
            5: SpellSlots(), 6: SpellSlots(), 7: SpellSlots(),
            8: SpellSlots(), 9: SpellSlots(),
        },
    )


class TestJsonRoundTrip:
    def test_basic_fields(self):
        char = _make_full_character()
        state = character_from_json(character_to_json(char))
        assert state["char_name"] == "Round Trip Hero"
        assert state["class_level"] == "Wizard 7"
        assert state["race"] == "High Elf"
        assert state["alignment"] == "Chaotic Good"
        assert state["background"] == "Sage"

    def test_ability_scores(self):
        char = _make_full_character()
        state = character_from_json(character_to_json(char))
        assert state["str_score"] == 8
        assert state["int_score"] == 18

    def test_none_ability_scores(self):
        char = _make_full_character()
        char.abilities = AbilityScores()
        state = character_from_json(character_to_json(char))
        assert state["str_score"] is None
        assert state["dex_score"] is None

    def test_saving_throw_profs(self):
        char = _make_full_character()
        state = character_from_json(character_to_json(char))
        assert state["save_int"] is True
        assert state["save_wis"] is True
        assert state["save_str"] is False

    def test_skill_profs(self):
        char = _make_full_character()
        state = character_from_json(character_to_json(char))
        assert state["prof_arcana"] is True
        assert state["prof_history"] is True
        assert state["prof_athletics"] is False

    def test_weapons(self):
        char = _make_full_character()
        state = character_from_json(character_to_json(char))
        assert state["wpn_name_0"] == "Dagger"
        assert state["wpn_atk_0"] == "+5"
        assert state["wpn_dmg_0"] == "1d4+2 piercing"
        assert state["wpn_name_1"] == "Staff"

    def test_spells(self):
        char = _make_full_character()
        state = character_from_json(character_to_json(char))
        assert state["num_cantrips"] == 3
        assert state["cantrip_0"] == "Fire Bolt"
        assert state["num_spells_1"] == 3
        assert state["spell_1_0_name"] == "Shield"
        assert state["spell_1_0_prep"] is True
        assert state["spell_1_2_prep"] is False

    def test_spell_slots(self):
        char = _make_full_character()
        state = character_from_json(character_to_json(char))
        assert state["slots_total_1"] == 4
        assert state["slots_remaining_1"] == 2
        assert state["slots_total_3"] == 3
        assert state["slots_remaining_3"] == 1

    def test_backstory_fields(self):
        char = _make_full_character()
        state = character_from_json(character_to_json(char))
        assert state["backstory"] == "A scholar who seeks forbidden knowledge."
        assert state["allies"] == "The Arcane Order"
        assert state["age"] == "120"

    def test_image_roundtrip(self):
        char = _make_full_character()
        fake_image = b"\x89PNG\r\n\x1a\nfakeimagedata"
        state = character_from_json(character_to_json(char, image_bytes=fake_image))
        assert state["_loaded_image_bytes"] == fake_image

    def test_no_image_no_key(self):
        char = _make_full_character()
        state = character_from_json(character_to_json(char))
        assert "_loaded_image_bytes" not in state


class TestPdfRoundTrip:
    @pytest.fixture
    def pdf_state(self):
        char = _make_full_character()
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            path = tmp.name
        try:
            fill_character_sheet(char, path)
            with open(path, "rb") as f:
                return character_from_pdf(f.read())
        finally:
            os.unlink(path)

    def test_basic_fields(self, pdf_state):
        assert pdf_state["char_name"] == "Round Trip Hero"
        assert pdf_state["class_level"] == "Wizard 7"
        assert pdf_state["race"] == "High Elf"
        assert pdf_state["background"] == "Sage"

    def test_ability_scores(self, pdf_state):
        assert pdf_state["str_score"] == 8
        assert pdf_state["int_score"] == 18

    def test_saving_throw_profs(self, pdf_state):
        assert pdf_state["save_int"] is True
        assert pdf_state["save_wis"] is True
        assert pdf_state["save_str"] is False

    def test_skill_profs(self, pdf_state):
        assert pdf_state["prof_arcana"] is True
        assert pdf_state["prof_history"] is True
        assert pdf_state["prof_athletics"] is False

    def test_weapons(self, pdf_state):
        assert pdf_state["wpn_name_0"] == "Dagger"
        assert pdf_state["wpn_name_1"] == "Staff"

    def test_spells(self, pdf_state):
        assert pdf_state["num_spells_1"] == 3
        assert pdf_state["spell_1_0_name"] == "Shield"
        assert pdf_state["spell_1_0_prep"] is True

    def test_spell_slots(self, pdf_state):
        assert pdf_state["slots_total_1"] == 4
        assert pdf_state["slots_remaining_1"] == 2

    def test_backstory(self, pdf_state):
        assert pdf_state["backstory"] == "A scholar who seeks forbidden knowledge."
        assert pdf_state["age"] == "120"