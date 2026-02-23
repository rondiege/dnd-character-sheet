from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AbilityScores:
    strength: Optional[int] = None
    dexterity: Optional[int] = None
    constitution: Optional[int] = None
    intelligence: Optional[int] = None
    wisdom: Optional[int] = None
    charisma: Optional[int] = None

    def modifier(self, score: Optional[int]) -> Optional[int]:
        if score is None:
            return None
        return (score - 10) // 2

    def str_mod(self) -> Optional[int]:
        return self.modifier(self.strength)

    def dex_mod(self) -> Optional[int]:
        return self.modifier(self.dexterity)

    def con_mod(self) -> Optional[int]:
        return self.modifier(self.constitution)

    def int_mod(self) -> Optional[int]:
        return self.modifier(self.intelligence)

    def wis_mod(self) -> Optional[int]:
        return self.modifier(self.wisdom)

    def cha_mod(self) -> Optional[int]:
        return self.modifier(self.charisma)


@dataclass
class Weapon:
    name: str = ""
    atk_bonus: str = ""
    damage: str = ""


@dataclass
class SpellSlots:
    total: int = 0
    remaining: int = 0


@dataclass
class Character:
    # Page 1 - Basic Info
    name: str = ""
    class_level: str = ""
    background: str = ""
    player_name: str = ""
    race: str = ""
    alignment: str = ""
    xp: str = ""

    # Ability Scores
    abilities: AbilityScores = field(default_factory=AbilityScores)

    # Proficiency
    proficiency_bonus: int = 2
    inspiration: str = ""

    # Saving Throw Proficiencies (True = proficient)
    save_prof_str: bool = False
    save_prof_dex: bool = False
    save_prof_con: bool = False
    save_prof_int: bool = False
    save_prof_wis: bool = False
    save_prof_cha: bool = False

    # Skill Proficiencies
    prof_acrobatics: bool = False
    prof_animal_handling: bool = False
    prof_arcana: bool = False
    prof_athletics: bool = False
    prof_deception: bool = False
    prof_history: bool = False
    prof_insight: bool = False
    prof_intimidation: bool = False
    prof_investigation: bool = False
    prof_medicine: bool = False
    prof_nature: bool = False
    prof_perception: bool = False
    prof_performance: bool = False
    prof_persuasion: bool = False
    prof_religion: bool = False
    prof_sleight_of_hand: bool = False
    prof_stealth: bool = False
    prof_survival: bool = False

    # Combat
    ac: str = ""
    initiative: str = ""
    speed: str = ""
    hp_max: str = ""
    hp_current: str = ""
    hp_temp: str = ""
    hit_dice_total: str = ""
    hit_dice: str = ""

    # Weapons (3 slots)
    weapons: list = field(default_factory=lambda: [Weapon(), Weapon(), Weapon()])

    # Text areas
    attacks_spellcasting: str = ""
    equipment: str = ""
    personality_traits: str = ""
    ideals: str = ""
    bonds: str = ""
    flaws: str = ""
    features_traits: str = ""
    proficiencies_languages: str = ""

    # Currency
    cp: str = ""
    sp: str = ""
    ep: str = ""
    gp: str = ""
    pp: str = ""

    # Passive Perception
    passive_perception: str = ""

    # Page 2 - Appearance & Backstory
    age: str = ""
    height: str = ""
    weight: str = ""
    eyes: str = ""
    skin: str = ""
    hair: str = ""
    backstory: str = ""
    allies: str = ""
    faction_name: str = ""
    additional_features: str = ""
    treasure: str = ""

    # Page 3 - Spellcasting
    spellcasting_class: str = ""
    spellcasting_ability: str = ""
    spell_save_dc: str = ""
    spell_attack_bonus: str = ""

    # Cantrips (level 0) - list of spell names
    cantrips: list = field(default_factory=list)

    # Spells by level (1-9) - each is a list of (spell_name, prepared: bool)
    spells_1: list = field(default_factory=list)
    spells_2: list = field(default_factory=list)
    spells_3: list = field(default_factory=list)
    spells_4: list = field(default_factory=list)
    spells_5: list = field(default_factory=list)
    spells_6: list = field(default_factory=list)
    spells_7: list = field(default_factory=list)
    spells_8: list = field(default_factory=list)
    spells_9: list = field(default_factory=list)

    # Spell slots per level
    spell_slots: dict = field(default_factory=lambda: {
        i: SpellSlots() for i in range(1, 10)
    })