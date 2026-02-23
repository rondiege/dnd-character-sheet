import re
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from pypdf.generic import BooleanObject, NameObject, TextStringObject
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from models import Character

TEMPLATE_PATH = Path(__file__).parent / "templates" / "5e_sheet_fillable.pdf"

# Checkbox field mappings (PDF field name -> character attribute)
# Saving throw proficiency checkboxes
SAVE_PROF_CHECKBOXES = {
    "Check Box 11": "save_prof_str",
    "Check Box 18": "save_prof_dex",
    "Check Box 19": "save_prof_con",
    "Check Box 20": "save_prof_int",
    "Check Box 21": "save_prof_wis",
    "Check Box 22": "save_prof_cha",
}

# Skill proficiency checkboxes
SKILL_PROF_CHECKBOXES = {
    "Check Box 23": "prof_acrobatics",
    "Check Box 24": "prof_animal_handling",
    "Check Box 25": "prof_arcana",
    "Check Box 26": "prof_athletics",
    "Check Box 27": "prof_deception",
    "Check Box 28": "prof_history",
    "Check Box 29": "prof_insight",
    "Check Box 30": "prof_intimidation",
    "Check Box 31": "prof_investigation",
    "Check Box 32": "prof_medicine",
    "Check Box 33": "prof_nature",
    "Check Box 34": "prof_perception",
    "Check Box 35": "prof_performance",
    "Check Box 36": "prof_persuasion",
    "Check Box 37": "prof_religion",
    "Check Box 38": "prof_sleight_of_hand",
    "Check Box 39": "prof_stealth",
    "Check Box 40": "prof_survival",
}

# Spell prepared checkboxes - maps spell level to list of checkbox field names
# These correspond to the "prepared" dot next to each spell on page 3
SPELL_PREPARED_CHECKBOXES = {
    1: [f"Check Box 30{i}" for i in range(10, 23)],   # 3010-3022
    2: [f"Check Box 30{i}" for i in range(23, 36)],   # 3023-3035
    3: [f"Check Box 30{i}" for i in range(36, 49)],   # 3036-3048
    4: [f"Check Box 30{i}" for i in range(49, 62)],   # 3049-3061
    5: [f"Check Box 30{i}" for i in range(62, 72)],   # 3062-3071
    6: [f"Check Box 30{i}" for i in range(72, 82)],   # 3072-3081
    7: [f"Check Box 30{i}" for i in range(82, 84)],   # 3082-3083 (+ more if needed)
}

# Spell text field mappings - maps spell level to list of text field names
CANTRIP_FIELDS = [f"Spells 10{i}" for i in range(14, 22)]  # Spells 1014-1021

SPELL_FIELDS = {
    1: [f"Spells 10{i}" for i in range(22, 35)],
    2: [f"Spells 10{i}" for i in range(35, 48)],
    3: [f"Spells 10{i}" for i in range(48, 62)],
    4: [f"Spells 10{i}" for i in range(62, 75)],
    5: [f"Spells 10{i}" for i in range(75, 85)],
    6: [f"Spells 10{i}" for i in range(85, 95)],
    7: [f"Spells 10{i}" for i in range(95, 100)]
       + [f"Spells 1010{i}" for i in range(0, 5)],
    8: [f"Spells 1010{i}" for i in range(5, 12)],
    9: [f"Spells 1010{i}" for i in range(12, 14)],
}


def _format_mod(value) -> str:
    if value is None:
        return ""
    return f"+{value}" if value >= 0 else str(value)


def _skill_mod(char: Character, ability_mod, prof_attr: str) -> str:
    if ability_mod is None:
        return ""
    bonus = ability_mod
    if getattr(char, prof_attr):
        bonus += char.proficiency_bonus
    return _format_mod(bonus)


def _save_mod(char: Character, ability_mod, prof_attr: str) -> str:
    if ability_mod is None:
        return ""
    bonus = ability_mod
    if getattr(char, prof_attr):
        bonus += char.proficiency_bonus
    return _format_mod(bonus)


def build_field_data(char: Character) -> dict:
    """Map a Character to a dict of PDF field name -> value."""
    a = char.abilities
    data = {}

    # Page 1 - Basic Info
    data["CharacterName"] = char.name
    data["ClassLevel"] = char.class_level
    data["Background"] = char.background
    data["PlayerName"] = char.player_name
    data["Race "] = char.race
    data["Alignment"] = char.alignment
    data["XP"] = char.xp

    # Ability Scores & Modifiers
    data["STR"] = str(a.strength) if a.strength is not None else ""
    data["STRmod"] = _format_mod(a.str_mod())
    data["DEX"] = str(a.dexterity) if a.dexterity is not None else ""
    data["DEXmod "] = _format_mod(a.dex_mod())
    data["CON"] = str(a.constitution) if a.constitution is not None else ""
    data["CONmod"] = _format_mod(a.con_mod())
    data["INT"] = str(a.intelligence) if a.intelligence is not None else ""
    data["INTmod"] = _format_mod(a.int_mod())
    data["WIS"] = str(a.wisdom) if a.wisdom is not None else ""
    data["WISmod"] = _format_mod(a.wis_mod())
    data["CHA"] = str(a.charisma) if a.charisma is not None else ""
    data["CHamod"] = _format_mod(a.cha_mod())

    # Proficiency & Inspiration
    data["ProfBonus"] = _format_mod(char.proficiency_bonus)
    data["Inspiration"] = char.inspiration

    # Saving Throws
    data["ST Strength"] = _save_mod(char, a.str_mod(), "save_prof_str")
    data["ST Dexterity"] = _save_mod(char, a.dex_mod(), "save_prof_dex")
    data["ST Constitution"] = _save_mod(char, a.con_mod(), "save_prof_con")
    data["ST Intelligence"] = _save_mod(char, a.int_mod(), "save_prof_int")
    data["ST Wisdom"] = _save_mod(char, a.wis_mod(), "save_prof_wis")
    data["ST Charisma"] = _save_mod(char, a.cha_mod(), "save_prof_cha")

    # Skills
    data["Acrobatics"] = _skill_mod(char, a.dex_mod(), "prof_acrobatics")
    data["Animal"] = _skill_mod(char, a.wis_mod(), "prof_animal_handling")
    data["Arcana"] = _skill_mod(char, a.int_mod(), "prof_arcana")
    data["Athletics"] = _skill_mod(char, a.str_mod(), "prof_athletics")
    data["Deception "] = _skill_mod(char, a.cha_mod(), "prof_deception")
    data["History "] = _skill_mod(char, a.int_mod(), "prof_history")
    data["Insight"] = _skill_mod(char, a.wis_mod(), "prof_insight")
    data["Intimidation"] = _skill_mod(char, a.cha_mod(), "prof_intimidation")
    data["Investigation "] = _skill_mod(char, a.int_mod(), "prof_investigation")
    data["Medicine"] = _skill_mod(char, a.wis_mod(), "prof_medicine")
    data["Nature"] = _skill_mod(char, a.int_mod(), "prof_nature")
    data["Perception "] = _skill_mod(char, a.wis_mod(), "prof_perception")
    data["Performance"] = _skill_mod(char, a.cha_mod(), "prof_performance")
    data["Persuasion"] = _skill_mod(char, a.cha_mod(), "prof_persuasion")
    data["Religion"] = _skill_mod(char, a.int_mod(), "prof_religion")
    data["SleightofHand"] = _skill_mod(char, a.dex_mod(), "prof_sleight_of_hand")
    data["Stealth "] = _skill_mod(char, a.dex_mod(), "prof_stealth")
    data["Survival"] = _skill_mod(char, a.wis_mod(), "prof_survival")

    # Passive Perception
    if char.passive_perception:
        data["Passive"] = char.passive_perception
    elif a.wis_mod() is not None:
        data["Passive"] = str(10 + a.wis_mod() + (char.proficiency_bonus if char.prof_perception else 0))
    else:
        data["Passive"] = ""

    # Combat
    data["AC"] = char.ac
    data["Initiative"] = char.initiative or _format_mod(a.dex_mod()) or ""
    data["Speed"] = char.speed
    data["HPMax"] = char.hp_max
    data["HPCurrent"] = char.hp_current
    data["HPTemp"] = char.hp_temp
    data["HDTotal"] = char.hit_dice_total
    data["HD"] = char.hit_dice

    # Weapons — fields for weapons 2/3 have trailing spaces, weapon 3 has double space
    data["Wpn Name"] = char.weapons[0].name
    data["Wpn1 AtkBonus"] = char.weapons[0].atk_bonus
    data["Wpn1 Damage"] = char.weapons[0].damage
    data["Wpn Name 2"] = char.weapons[1].name
    data["Wpn2 AtkBonus "] = char.weapons[1].atk_bonus
    data["Wpn2 Damage "] = char.weapons[1].damage
    data["Wpn Name 3"] = char.weapons[2].name
    data["Wpn3 AtkBonus  "] = char.weapons[2].atk_bonus
    data["Wpn3 Damage "] = char.weapons[2].damage

    # Text areas
    data["AttacksSpellcasting"] = char.attacks_spellcasting
    data["Equipment"] = char.equipment
    data["PersonalityTraits "] = char.personality_traits
    data["Ideals"] = char.ideals
    data["Bonds"] = char.bonds
    data["Flaws"] = char.flaws
    data["Features and Traits"] = char.features_traits
    data["ProficienciesLang"] = char.proficiencies_languages

    # Currency
    data["CP"] = char.cp
    data["SP"] = char.sp
    data["EP"] = char.ep
    data["GP"] = char.gp
    data["PP"] = char.pp

    # Page 2 - Appearance & Backstory
    data["CharacterName 2"] = char.name
    data["Age"] = char.age
    data["Height"] = char.height
    data["Weight"] = char.weight
    data["Eyes"] = char.eyes
    data["Skin"] = char.skin
    data["Hair"] = char.hair
    data["Backstory"] = char.backstory
    data["Allies"] = char.allies
    data["FactionName"] = char.faction_name
    data["Feat+Traits"] = char.additional_features
    data["Treasure"] = char.treasure

    # Page 3 - Spellcasting header
    data["Spellcasting Class 2"] = char.spellcasting_class
    data["SpellcastingAbility 2"] = char.spellcasting_ability
    data["SpellSaveDC  2"] = char.spell_save_dc
    data["SpellAtkBonus 2"] = char.spell_attack_bonus

    # Cantrips
    for i, spell_name in enumerate(char.cantrips):
        if i < len(CANTRIP_FIELDS):
            data[CANTRIP_FIELDS[i]] = spell_name

    # Spells by level
    for level in range(1, 10):
        spells = getattr(char, f"spells_{level}", [])
        fields = SPELL_FIELDS.get(level, [])
        for i, (spell_name, _prepared) in enumerate(spells):
            if i < len(fields):
                data[fields[i]] = spell_name

    # Spell slots
    for level in range(1, 10):
        slots = char.spell_slots[level]
        data[f"SlotsTotal {level + 18}"] = str(slots.total) if slots.total else ""
        data[f"SlotsRemaining {level + 18}"] = str(slots.remaining) if slots.remaining else ""

    return data


def build_checkbox_data(char: Character) -> dict:
    """Map a Character to a dict of PDF checkbox field name -> bool."""
    checks = {}

    for pdf_field, attr in SAVE_PROF_CHECKBOXES.items():
        checks[pdf_field] = getattr(char, attr)

    for pdf_field, attr in SKILL_PROF_CHECKBOXES.items():
        checks[pdf_field] = getattr(char, attr)

    # Spell prepared checkboxes
    for level, cb_fields in SPELL_PREPARED_CHECKBOXES.items():
        spells = getattr(char, f"spells_{level}", [])
        for i, (_name, prepared) in enumerate(spells):
            if i < len(cb_fields):
                checks[cb_fields[i]] = prepared

    return checks


def _create_image_overlay(image_bytes: bytes, page_width=612, page_height=792) -> BytesIO:
    """Create a single-page PDF with the character image positioned in the image box."""
    # CHARACTER IMAGE rect on page 2: [36.48, 443.40, 199.17, 661.50]
    x, y, x2, y2 = 36.48, 443.40, 199.17, 661.50
    box_w, box_h = x2 - x, y2 - y

    img = ImageReader(BytesIO(image_bytes))
    img_w, img_h = img.getSize()

    # Scale to fit the box while preserving aspect ratio
    scale = min(box_w / img_w, box_h / img_h)
    draw_w, draw_h = img_w * scale, img_h * scale

    # Center in the box
    draw_x = x + (box_w - draw_w) / 2
    draw_y = y + (box_h - draw_h) / 2

    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=(page_width, page_height))
    c.drawImage(img, draw_x, draw_y, draw_w, draw_h, preserveAspectRatio=True, mask="auto")
    c.save()
    buf.seek(0)
    return buf


def fill_character_sheet(char: Character, output_path: str, image_bytes: bytes = None) -> str:
    """Fill the PDF template with character data and save to output_path."""
    reader = PdfReader(str(TEMPLATE_PATH))
    writer = PdfWriter(clone_from=reader)

    text_data = build_field_data(char)
    checkbox_data = build_checkbox_data(char)

    # Set all text fields to auto-fit font size (size 0) BEFORE filling
    for page in writer.pages:
        annots = page.get("/Annots")
        if not annots:
            continue
        for annot in annots:
            obj = annot.get_object()
            if obj.get("/FT") != "/Tx":
                continue
            da = obj.get("/DA", "")
            if da:
                new_da = re.sub(r"(\S+\s+)\d+(\s+Tf)", r"\g<1>0\2", str(da))
                obj[NameObject("/DA")] = TextStringObject(new_da)

    # Fill text fields
    for field_name, value in text_data.items():
        if value:
            writer.update_page_form_field_values(None, {field_name: value})

    # Tell PDF viewer to regenerate field appearances (respects auto-fit font size)
    if "/AcroForm" in writer._root_object:
        writer._root_object["/AcroForm"][NameObject("/NeedAppearances")] = BooleanObject(True)

    # Fill checkboxes
    for field_name, checked in checkbox_data.items():
        if checked:
            writer.update_page_form_field_values(
                None, {field_name: "/Yes"}, auto_regenerate=False
            )

    # Overlay character image on page 2
    if image_bytes:
        overlay_buf = _create_image_overlay(image_bytes)
        overlay_reader = PdfReader(overlay_buf)
        writer.pages[1].merge_page(overlay_reader.pages[0])

    with open(output_path, "wb") as f:
        writer.write(f)

    return output_path