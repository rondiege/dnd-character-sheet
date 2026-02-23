import base64
import json
from pypdf import PdfReader
from models import Character, AbilityScores, Weapon, SpellSlots

# Reverse mapping: PDF field name -> (spell_level, slot_index)
# Built from the forward mappings in pdf_filler.py
CANTRIP_FIELDS = [f"Spells 10{i}" for i in range(14, 22)]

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

SPELL_PREPARED_CHECKBOXES = {
    1: [f"Check Box 30{i}" for i in range(10, 23)],
    2: [f"Check Box 30{i}" for i in range(23, 36)],
    3: [f"Check Box 30{i}" for i in range(36, 49)],
    4: [f"Check Box 30{i}" for i in range(49, 62)],
    5: [f"Check Box 30{i}" for i in range(62, 72)],
    6: [f"Check Box 30{i}" for i in range(72, 82)],
    7: [f"Check Box 30{i}" for i in range(82, 84)],
}

SAVE_PROF_CHECKBOXES = {
    "Check Box 11": "save_prof_str",
    "Check Box 18": "save_prof_dex",
    "Check Box 19": "save_prof_con",
    "Check Box 20": "save_prof_int",
    "Check Box 21": "save_prof_wis",
    "Check Box 22": "save_prof_cha",
}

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


def character_to_dict(char: Character, image_bytes: bytes = None) -> dict:
    """Serialize a Character to a JSON-safe dict."""
    d = {
        "name": char.name,
        "class_level": char.class_level,
        "background": char.background,
        "player_name": char.player_name,
        "race": char.race,
        "alignment": char.alignment,
        "xp": char.xp,
        "abilities": {
            "strength": char.abilities.strength,
            "dexterity": char.abilities.dexterity,
            "constitution": char.abilities.constitution,
            "intelligence": char.abilities.intelligence,
            "wisdom": char.abilities.wisdom,
            "charisma": char.abilities.charisma,
        },
        "proficiency_bonus": char.proficiency_bonus,
        "inspiration": char.inspiration,
        "save_profs": {
            "str": char.save_prof_str, "dex": char.save_prof_dex,
            "con": char.save_prof_con, "int": char.save_prof_int,
            "wis": char.save_prof_wis, "cha": char.save_prof_cha,
        },
        "skill_profs": {
            "acrobatics": char.prof_acrobatics, "animal_handling": char.prof_animal_handling,
            "arcana": char.prof_arcana, "athletics": char.prof_athletics,
            "deception": char.prof_deception, "history": char.prof_history,
            "insight": char.prof_insight, "intimidation": char.prof_intimidation,
            "investigation": char.prof_investigation, "medicine": char.prof_medicine,
            "nature": char.prof_nature, "perception": char.prof_perception,
            "performance": char.prof_performance, "persuasion": char.prof_persuasion,
            "religion": char.prof_religion, "sleight_of_hand": char.prof_sleight_of_hand,
            "stealth": char.prof_stealth, "survival": char.prof_survival,
        },
        "ac": char.ac, "initiative": char.initiative, "speed": char.speed,
        "hp_max": char.hp_max, "hp_current": char.hp_current, "hp_temp": char.hp_temp,
        "hit_dice_total": char.hit_dice_total, "hit_dice": char.hit_dice,
        "weapons": [{"name": w.name, "atk_bonus": w.atk_bonus, "damage": w.damage}
                     for w in char.weapons],
        "attacks_spellcasting": char.attacks_spellcasting,
        "equipment": char.equipment,
        "personality_traits": char.personality_traits,
        "ideals": char.ideals, "bonds": char.bonds, "flaws": char.flaws,
        "features_traits": char.features_traits,
        "proficiencies_languages": char.proficiencies_languages,
        "cp": char.cp, "sp": char.sp, "ep": char.ep, "gp": char.gp, "pp": char.pp,
        "passive_perception": char.passive_perception,
        "age": char.age, "height": char.height, "weight": char.weight,
        "eyes": char.eyes, "skin": char.skin, "hair": char.hair,
        "backstory": char.backstory, "allies": char.allies,
        "faction_name": char.faction_name,
        "additional_features": char.additional_features,
        "treasure": char.treasure,
        "spellcasting_class": char.spellcasting_class,
        "spellcasting_ability": char.spellcasting_ability,
        "spell_save_dc": char.spell_save_dc,
        "spell_attack_bonus": char.spell_attack_bonus,
        "cantrips": char.cantrips,
        "spells": {
            str(level): [{"name": name, "prepared": prep}
                         for name, prep in getattr(char, f"spells_{level}")]
            for level in range(1, 10)
        },
        "spell_slots": {
            str(level): {"total": s.total, "remaining": s.remaining}
            for level, s in char.spell_slots.items()
        },
    }
    if image_bytes:
        d["image_base64"] = base64.b64encode(image_bytes).decode("ascii")
    return d


def character_to_json(char: Character, image_bytes: bytes = None) -> str:
    return json.dumps(character_to_dict(char, image_bytes=image_bytes), indent=2)


def character_from_json(json_str: str) -> dict:
    """Parse JSON into a flat dict suitable for populating session_state."""
    data = json.loads(json_str)
    state = {}

    state["char_name"] = data.get("name", "")
    state["class_level"] = data.get("class_level", "")
    state["background"] = data.get("background", "")
    state["player_name"] = data.get("player_name", "")
    state["race"] = data.get("race", "")
    state["alignment"] = data.get("alignment", "")
    state["xp"] = data.get("xp", "")

    abilities = data.get("abilities", {})
    state["str_score"] = abilities.get("strength")
    state["dex_score"] = abilities.get("dexterity")
    state["con_score"] = abilities.get("constitution")
    state["int_score"] = abilities.get("intelligence")
    state["wis_score"] = abilities.get("wisdom")
    state["cha_score"] = abilities.get("charisma")

    state["proficiency_bonus"] = data.get("proficiency_bonus", 2)

    save_profs = data.get("save_profs", {})
    state["save_str"] = save_profs.get("str", False)
    state["save_dex"] = save_profs.get("dex", False)
    state["save_con"] = save_profs.get("con", False)
    state["save_int"] = save_profs.get("int", False)
    state["save_wis"] = save_profs.get("wis", False)
    state["save_cha"] = save_profs.get("cha", False)

    skill_profs = data.get("skill_profs", {})
    for skill, val in skill_profs.items():
        state[f"prof_{skill}"] = val

    state["ac"] = data.get("ac", "")
    state["initiative"] = data.get("initiative", "")
    state["speed"] = data.get("speed", "")
    state["hp_max"] = data.get("hp_max", "")
    state["hp_current"] = data.get("hp_current", "")
    state["hp_temp"] = data.get("hp_temp", "")
    state["hit_dice_total"] = data.get("hit_dice_total", "")
    state["hit_dice"] = data.get("hit_dice", "")

    weapons = data.get("weapons", [{}, {}, {}])
    for i, w in enumerate(weapons[:3]):
        state[f"wpn_name_{i}"] = w.get("name", "")
        state[f"wpn_atk_{i}"] = w.get("atk_bonus", "")
        state[f"wpn_dmg_{i}"] = w.get("damage", "")

    state["attacks_spellcasting"] = data.get("attacks_spellcasting", "")
    state["equipment"] = data.get("equipment", "")
    state["personality_traits"] = data.get("personality_traits", "")
    state["ideals"] = data.get("ideals", "")
    state["bonds"] = data.get("bonds", "")
    state["flaws"] = data.get("flaws", "")
    state["features_traits"] = data.get("features_traits", "")
    state["proficiencies_languages"] = data.get("proficiencies_languages", "")
    state["cp"] = data.get("cp", "")
    state["sp"] = data.get("sp", "")
    state["ep"] = data.get("ep", "")
    state["gp"] = data.get("gp", "")
    state["pp"] = data.get("pp", "")

    state["age"] = data.get("age", "")
    state["height"] = data.get("height", "")
    state["weight"] = data.get("weight", "")
    state["eyes"] = data.get("eyes", "")
    state["skin"] = data.get("skin", "")
    state["hair"] = data.get("hair", "")
    state["backstory"] = data.get("backstory", "")
    state["allies"] = data.get("allies", "")
    state["faction_name"] = data.get("faction_name", "")
    state["additional_features"] = data.get("additional_features", "")
    state["treasure"] = data.get("treasure", "")

    state["spellcasting_class"] = data.get("spellcasting_class", "")
    state["spellcasting_ability"] = data.get("spellcasting_ability", "")
    state["spell_save_dc"] = data.get("spell_save_dc", "")
    state["spell_attack_bonus"] = data.get("spell_attack_bonus", "")

    cantrips = data.get("cantrips", [])
    state["num_cantrips"] = len(cantrips)
    for i, name in enumerate(cantrips):
        state[f"cantrip_{i}"] = name

    spells = data.get("spells", {})
    spell_slots = data.get("spell_slots", {})
    for level in range(1, 10):
        level_spells = spells.get(str(level), [])
        slots = spell_slots.get(str(level), {})
        state[f"slots_total_{level}"] = slots.get("total", 0)
        state[f"slots_remaining_{level}"] = slots.get("remaining", 0)
        state[f"num_spells_{level}"] = len(level_spells)
        for i, spell in enumerate(level_spells):
            state[f"spell_{level}_{i}_name"] = spell.get("name", "")
            state[f"spell_{level}_{i}_prep"] = spell.get("prepared", False)

    img_b64 = data.get("image_base64")
    if img_b64:
        state["_loaded_image_bytes"] = base64.b64decode(img_b64)

    return state


def _is_checked(value) -> bool:
    return value not in (None, "", "/Off", "Off", False)


def _safe_int(value, default=10) -> int:
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def character_from_pdf(pdf_bytes: bytes) -> dict:
    """Read a filled PDF and return a flat dict for populating session_state."""
    from io import BytesIO
    reader = PdfReader(BytesIO(pdf_bytes))
    fields = reader.get_fields() or {}

    # Build a lookup that maps stripped names to actual field names,
    # so we don't need to know about trailing spaces
    _field_lookup = {}
    for k in fields:
        _field_lookup[k.strip()] = k

    def get(name, default=""):
        actual_name = _field_lookup.get(name.strip(), name)
        field = fields.get(actual_name, {})
        val = field.get("/V", default)
        if val is None:
            return default
        return str(val) if val else default

    state = {}

    state["char_name"] = get("CharacterName")
    state["class_level"] = get("ClassLevel")
    state["background"] = get("Background")
    state["player_name"] = get("PlayerName")
    state["race"] = get("Race")
    state["alignment"] = get("Alignment")
    state["xp"] = get("XP")

    state["str_score"] = _safe_int(get("STR"), None)
    state["dex_score"] = _safe_int(get("DEX"), None)
    state["con_score"] = _safe_int(get("CON"), None)
    state["int_score"] = _safe_int(get("INT"), None)
    state["wis_score"] = _safe_int(get("WIS"), None)
    state["cha_score"] = _safe_int(get("CHA"), None)

    prof_str = get("ProfBonus")
    state["proficiency_bonus"] = _safe_int(prof_str.replace("+", ""), 2)

    for cb_field, attr in SAVE_PROF_CHECKBOXES.items():
        field = fields.get(cb_field, {})
        state[attr.replace("save_prof_", "save_")] = _is_checked(field.get("/V"))

    for cb_field, attr in SKILL_PROF_CHECKBOXES.items():
        field = fields.get(cb_field, {})
        state[attr] = _is_checked(field.get("/V"))

    state["ac"] = get("AC")
    state["initiative"] = get("Initiative")
    state["speed"] = get("Speed")
    state["hp_max"] = get("HPMax")
    state["hp_current"] = get("HPCurrent")
    state["hp_temp"] = get("HPTemp")
    state["hit_dice_total"] = get("HDTotal")
    state["hit_dice"] = get("HD")

    state["wpn_name_0"] = get("Wpn Name")
    state["wpn_atk_0"] = get("Wpn1 AtkBonus")
    state["wpn_dmg_0"] = get("Wpn1 Damage")
    state["wpn_name_1"] = get("Wpn Name 2")
    state["wpn_atk_1"] = get("Wpn2 AtkBonus ")
    state["wpn_dmg_1"] = get("Wpn2 Damage ")
    state["wpn_name_2"] = get("Wpn Name 3")
    state["wpn_atk_2"] = get("Wpn3 AtkBonus  ")
    state["wpn_dmg_2"] = get("Wpn3 Damage ")

    state["attacks_spellcasting"] = get("AttacksSpellcasting")
    state["equipment"] = get("Equipment")
    state["personality_traits"] = get("PersonalityTraits ")
    state["ideals"] = get("Ideals")
    state["bonds"] = get("Bonds")
    state["flaws"] = get("Flaws")
    state["features_traits"] = get("Features and Traits")
    state["proficiencies_languages"] = get("ProficienciesLang")
    state["cp"] = get("CP")
    state["sp"] = get("SP")
    state["ep"] = get("EP")
    state["gp"] = get("GP")
    state["pp"] = get("PP")

    state["age"] = get("Age")
    state["height"] = get("Height")
    state["weight"] = get("Weight")
    state["eyes"] = get("Eyes")
    state["skin"] = get("Skin")
    state["hair"] = get("Hair")
    state["backstory"] = get("Backstory")
    state["allies"] = get("Allies")
    state["faction_name"] = get("FactionName")
    state["additional_features"] = get("Feat+Traits")
    state["treasure"] = get("Treasure")

    state["spellcasting_class"] = get("Spellcasting Class 2")
    state["spellcasting_ability"] = get("SpellcastingAbility 2")
    state["spell_save_dc"] = get("SpellSaveDC  2")
    state["spell_attack_bonus"] = get("SpellAtkBonus 2")

    cantrips = [get(f) for f in CANTRIP_FIELDS if get(f)]
    state["num_cantrips"] = len(cantrips)
    for i, name in enumerate(cantrips):
        state[f"cantrip_{i}"] = name

    for level in range(1, 10):
        state[f"slots_total_{level}"] = _safe_int(get(f"SlotsTotal {level + 18}"), 0)
        state[f"slots_remaining_{level}"] = _safe_int(get(f"SlotsRemaining {level + 18}"), 0)

        spell_fields = SPELL_FIELDS.get(level, [])
        prep_fields = SPELL_PREPARED_CHECKBOXES.get(level, [])
        level_spells = []
        for i, sf in enumerate(spell_fields):
            spell_name = get(sf)
            if spell_name:
                prepped = False
                if i < len(prep_fields):
                    pf = fields.get(prep_fields[i], {})
                    prepped = _is_checked(pf.get("/V"))
                level_spells.append((spell_name, prepped))

        state[f"num_spells_{level}"] = len(level_spells)
        for i, (name, prep) in enumerate(level_spells):
            state[f"spell_{level}_{i}_name"] = name
            state[f"spell_{level}_{i}_prep"] = prep

    return state