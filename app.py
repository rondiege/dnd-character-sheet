import streamlit as st
from models import Character, AbilityScores, Weapon, SpellSlots
from pdf_filler import fill_character_sheet
from character_io import character_to_json, character_from_json, character_from_pdf
import tempfile
import os
from datetime import datetime

st.set_page_config(page_title="D&D Character Sheet Generator", layout="wide")

ALIGNMENT_OPTIONS = [
    "", "Lawful Good", "Neutral Good", "Chaotic Good",
    "Lawful Neutral", "True Neutral", "Chaotic Neutral",
    "Lawful Evil", "Neutral Evil", "Chaotic Evil",
]

SKILLS = {
    "Acrobatics": "dex", "Animal Handling": "wis", "Arcana": "int",
    "Athletics": "str", "Deception": "cha", "History": "int",
    "Insight": "wis", "Intimidation": "cha", "Investigation": "int",
    "Medicine": "wis", "Nature": "int", "Perception": "wis",
    "Performance": "cha", "Persuasion": "cha", "Religion": "int",
    "Sleight of Hand": "dex", "Stealth": "dex", "Survival": "wis",
}

SKILL_ATTR_MAP = {
    "Acrobatics": "prof_acrobatics", "Animal Handling": "prof_animal_handling",
    "Arcana": "prof_arcana", "Athletics": "prof_athletics",
    "Deception": "prof_deception", "History": "prof_history",
    "Insight": "prof_insight", "Intimidation": "prof_intimidation",
    "Investigation": "prof_investigation", "Medicine": "prof_medicine",
    "Nature": "prof_nature", "Perception": "prof_perception",
    "Performance": "prof_performance", "Persuasion": "prof_persuasion",
    "Religion": "prof_religion", "Sleight of Hand": "prof_sleight_of_hand",
    "Stealth": "prof_stealth", "Survival": "prof_survival",
}

# --- Sidebar: Save / Load ---
with st.sidebar:
    st.header("Save / Load Character")

    st.subheader("Load")
    load_file = st.file_uploader(
        "Load a character", type=["json", "pdf"],
        help="Upload a .json save file or a previously filled character sheet PDF.",
    )
    if load_file and st.session_state.get("_loaded_file") != load_file.name:
        try:
            if load_file.name.endswith(".json"):
                state = character_from_json(load_file.getvalue().decode("utf-8"))
            else:
                state = character_from_pdf(load_file.getvalue())

            for key, val in state.items():
                st.session_state[key] = val
            st.session_state["_loaded_file"] = load_file.name
            st.rerun()
        except Exception as e:
            st.error(f"Failed to load: {e}")

    st.divider()
    st.subheader("Save")
    st.caption("Fill in the form, then click Save to download a .json file you can reload later.")

st.title("D&D 5e Character Sheet Generator")

# --- Page 1: Basic Info & Stats ---
tab1, tab2, tab3 = st.tabs(["Stats & Combat", "Backstory & Appearance", "Spellcasting"])

with tab1:
    st.header("Basic Info")
    col1, col2, col3 = st.columns(3)
    with col1:
        char_name = st.text_input("Character Name", key="char_name")
        race = st.text_input("Race", key="race")
        background = st.text_input("Background", key="background")
    with col2:
        class_level = st.text_input("Class & Level", placeholder="Fighter 5", key="class_level")
        alignment = st.selectbox("Alignment", ALIGNMENT_OPTIONS, key="alignment")
        xp = st.text_input("Experience Points", key="xp")
    with col3:
        player_name = st.text_input("Player Name", key="player_name")
        proficiency_bonus = st.number_input("Proficiency Bonus", min_value=2, max_value=6, value=2,
                                            key="proficiency_bonus")

    st.divider()
    st.header("Ability Scores")
    acol1, acol2, acol3, acol4, acol5, acol6 = st.columns(6)
    with acol1:
        str_score = st.number_input("STR", min_value=0, max_value=30, value=None,
                                    placeholder=" ", key="str_score")
    with acol2:
        dex_score = st.number_input("DEX", min_value=0, max_value=30, value=None,
                                    placeholder=" ", key="dex_score")
    with acol3:
        con_score = st.number_input("CON", min_value=0, max_value=30, value=None,
                                    placeholder=" ", key="con_score")
    with acol4:
        int_score = st.number_input("INT", min_value=0, max_value=30, value=None,
                                    placeholder=" ", key="int_score")
    with acol5:
        wis_score = st.number_input("WIS", min_value=0, max_value=30, value=None,
                                    placeholder=" ", key="wis_score")
    with acol6:
        cha_score = st.number_input("CHA", min_value=0, max_value=30, value=None,
                                    placeholder=" ", key="cha_score")

    st.divider()
    st.header("Saving Throw Proficiencies")
    scol1, scol2, scol3, scol4, scol5, scol6 = st.columns(6)
    with scol1:
        save_str = st.checkbox("STR Save", key="save_str")
    with scol2:
        save_dex = st.checkbox("DEX Save", key="save_dex")
    with scol3:
        save_con = st.checkbox("CON Save", key="save_con")
    with scol4:
        save_int = st.checkbox("INT Save", key="save_int")
    with scol5:
        save_wis = st.checkbox("WIS Save", key="save_wis")
    with scol6:
        save_cha = st.checkbox("CHA Save", key="save_cha")

    st.divider()
    st.header("Skill Proficiencies")
    skill_profs = {}
    cols = st.columns(3)
    skill_list = list(SKILLS.keys())
    for i, skill_name in enumerate(skill_list):
        ability = SKILLS[skill_name].upper()
        attr_name = SKILL_ATTR_MAP[skill_name]
        with cols[i % 3]:
            skill_profs[skill_name] = st.checkbox(f"{skill_name} ({ability})", key=attr_name)

    st.divider()
    st.header("Combat")
    ccol1, ccol2, ccol3 = st.columns(3)
    with ccol1:
        ac = st.text_input("Armor Class", key="ac")
        hp_max = st.text_input("HP Maximum", key="hp_max")
        hit_dice_total = st.text_input("Hit Dice Total", placeholder="5d10", key="hit_dice_total")
    with ccol2:
        initiative = st.text_input("Initiative (leave blank to auto-calc from DEX)", key="initiative")
        hp_current = st.text_input("Current HP", key="hp_current")
        hit_dice = st.text_input("Hit Dice", key="hit_dice")
    with ccol3:
        speed = st.text_input("Speed", placeholder="30 ft", key="speed")
        hp_temp = st.text_input("Temporary HP", key="hp_temp")

    st.divider()
    st.header("Weapons")
    for i in range(3):
        wcol1, wcol2, wcol3 = st.columns(3)
        with wcol1:
            st.text_input(f"Weapon {i+1} Name", key=f"wpn_name_{i}")
        with wcol2:
            st.text_input(f"Weapon {i+1} Atk Bonus", key=f"wpn_atk_{i}")
        with wcol3:
            st.text_input(f"Weapon {i+1} Damage", key=f"wpn_dmg_{i}")

    st.divider()
    col_left, col_right = st.columns(2)
    with col_left:
        st.header("Equipment & Currency")
        equipment = st.text_area("Equipment", height=150, key="equipment")
        cur1, cur2, cur3, cur4, cur5 = st.columns(5)
        with cur1:
            cp = st.text_input("CP", key="cp")
        with cur2:
            sp = st.text_input("SP", key="sp")
        with cur3:
            ep = st.text_input("EP", key="ep")
        with cur4:
            gp = st.text_input("GP", key="gp")
        with cur5:
            pp = st.text_input("PP", key="pp")

    with col_right:
        st.header("Personality")
        personality_traits = st.text_area("Personality Traits", height=68, key="personality_traits")
        ideals = st.text_area("Ideals", height=68, key="ideals")
        bonds = st.text_area("Bonds", height=68, key="bonds")
        flaws = st.text_area("Flaws", height=68, key="flaws")

    attacks_spellcasting = st.text_area("Attacks & Spellcasting Notes", key="attacks_spellcasting")
    features_traits = st.text_area("Features & Traits", height=150, key="features_traits")
    proficiencies_languages = st.text_area("Other Proficiencies & Languages", height=100,
                                           key="proficiencies_languages")

# --- Page 2: Backstory & Appearance ---
with tab2:
    st.header("Character Image")
    char_image = st.file_uploader(
        "Upload a character image", type=["png", "jpg", "jpeg", "webp"],
        help="This will appear in the character image box on page 2 of the sheet.",
    )
    if char_image:
        st.session_state["_loaded_image_bytes"] = char_image.getvalue()
        st.image(char_image, width=200, caption="Character preview")
    elif st.session_state.get("_loaded_image_bytes"):
        st.image(st.session_state["_loaded_image_bytes"], width=200,
                 caption="Character preview (from save file)")

    st.header("Appearance")
    ap1, ap2, ap3 = st.columns(3)
    with ap1:
        age = st.text_input("Age", key="age")
        eyes = st.text_input("Eyes", key="eyes")
    with ap2:
        height = st.text_input("Height", key="height")
        skin = st.text_input("Skin", key="skin")
    with ap3:
        weight = st.text_input("Weight", key="weight")
        hair = st.text_input("Hair", key="hair")

    st.divider()
    backstory = st.text_area("Character Backstory", height=250, key="backstory")
    allies = st.text_area("Allies & Organizations", height=100, key="allies")
    faction_name = st.text_input("Faction Name", key="faction_name")
    additional_features = st.text_area("Additional Features & Traits", height=100,
                                       key="additional_features")
    treasure = st.text_area("Treasure", height=100, key="treasure")

# --- Page 3: Spellcasting ---
with tab3:
    st.header("Spellcasting Info")
    sp1, sp2, sp3, sp4 = st.columns(4)
    with sp1:
        spellcasting_class = st.text_input("Spellcasting Class", key="spellcasting_class")
    with sp2:
        spellcasting_ability = st.text_input("Spellcasting Ability", key="spellcasting_ability")
    with sp3:
        spell_save_dc = st.text_input("Spell Save DC", key="spell_save_dc")
    with sp4:
        spell_attack_bonus = st.text_input("Spell Attack Bonus", key="spell_attack_bonus")

    st.divider()
    st.subheader("Cantrips")
    num_cantrips = st.number_input("Number of cantrips", min_value=0, max_value=8, value=0,
                                   key="num_cantrips")
    cantrip_names = []
    if num_cantrips > 0:
        cantrip_cols = st.columns(min(num_cantrips, 4))
        for i in range(num_cantrips):
            with cantrip_cols[i % 4]:
                cantrip_names.append(st.text_input(f"Cantrip {i+1}", key=f"cantrip_{i}"))

    for level in range(1, 10):
        st.divider()
        st.subheader(f"Level {level} Spells")
        slot_c1, slot_c2, spell_count_c = st.columns(3)
        with slot_c1:
            st.number_input(f"Lv{level} Slots Total", min_value=0, max_value=10, value=0,
                            key=f"slots_total_{level}")
        with slot_c2:
            st.number_input(f"Lv{level} Slots Remaining", min_value=0, max_value=10, value=0,
                            key=f"slots_remaining_{level}")
        with spell_count_c:
            num_spells = st.number_input(f"Lv{level} Number of spells", min_value=0,
                                         max_value=13, value=0, key=f"num_spells_{level}")

        if num_spells > 0:
            for i in range(num_spells):
                sc1, sc2 = st.columns([3, 1])
                with sc1:
                    st.text_input(f"Spell name", key=f"spell_{level}_{i}_name")
                with sc2:
                    st.checkbox("Prepared", key=f"spell_{level}_{i}_prep")


# --- Build Character & Generate ---

def _build_character():
    """Assemble a Character from current session_state / widget values."""
    weapons = [
        Weapon(
            name=st.session_state.get(f"wpn_name_{i}", ""),
            atk_bonus=st.session_state.get(f"wpn_atk_{i}", ""),
            damage=st.session_state.get(f"wpn_dmg_{i}", ""),
        )
        for i in range(3)
    ]

    spell_slots = {}
    for level in range(1, 10):
        spell_slots[level] = SpellSlots(
            total=st.session_state.get(f"slots_total_{level}", 0),
            remaining=st.session_state.get(f"slots_remaining_{level}", 0),
        )

    spells_by_level = {}
    for level in range(1, 10):
        num = st.session_state.get(f"num_spells_{level}", 0)
        spells = []
        for i in range(num):
            name = st.session_state.get(f"spell_{level}_{i}_name", "")
            prep = st.session_state.get(f"spell_{level}_{i}_prep", False)
            if name:
                spells.append((name, prep))
        spells_by_level[level] = spells

    return Character(
        name=char_name,
        class_level=class_level,
        background=background,
        player_name=player_name,
        race=race,
        alignment=alignment,
        xp=xp,
        abilities=AbilityScores(
            strength=str_score, dexterity=dex_score, constitution=con_score,
            intelligence=int_score, wisdom=wis_score, charisma=cha_score,
        ),
        proficiency_bonus=proficiency_bonus,
        save_prof_str=save_str, save_prof_dex=save_dex,
        save_prof_con=save_con, save_prof_int=save_int,
        save_prof_wis=save_wis, save_prof_cha=save_cha,
        **{SKILL_ATTR_MAP[s]: v for s, v in skill_profs.items()},
        ac=ac, initiative=initiative, speed=speed,
        hp_max=hp_max, hp_current=hp_current, hp_temp=hp_temp,
        hit_dice_total=hit_dice_total, hit_dice=hit_dice,
        weapons=weapons,
        attacks_spellcasting=attacks_spellcasting,
        equipment=equipment,
        personality_traits=personality_traits,
        ideals=ideals, bonds=bonds, flaws=flaws,
        features_traits=features_traits,
        proficiencies_languages=proficiencies_languages,
        cp=cp, sp=sp, ep=ep, gp=gp, pp=pp,
        age=age, height=height, weight=weight,
        eyes=eyes, skin=skin, hair=hair,
        backstory=backstory, allies=allies,
        faction_name=faction_name,
        additional_features=additional_features,
        treasure=treasure,
        spellcasting_class=spellcasting_class,
        spellcasting_ability=spellcasting_ability,
        spell_save_dc=spell_save_dc,
        spell_attack_bonus=spell_attack_bonus,
        cantrips=[c for c in cantrip_names if c],
        spells_1=spells_by_level.get(1, []),
        spells_2=spells_by_level.get(2, []),
        spells_3=spells_by_level.get(3, []),
        spells_4=spells_by_level.get(4, []),
        spells_5=spells_by_level.get(5, []),
        spells_6=spells_by_level.get(6, []),
        spells_7=spells_by_level.get(7, []),
        spells_8=spells_by_level.get(8, []),
        spells_9=spells_by_level.get(9, []),
        spell_slots=spell_slots,
    )


# --- Action Buttons ---
st.divider()
btn_col1, btn_col2 = st.columns(2)

with btn_col1:
    if st.button("Generate Character Sheet PDF", type="primary", use_container_width=True):
        char = _build_character()
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            output_path = tmp.name
        try:
            image_data = st.session_state.get("_loaded_image_bytes")
            fill_character_sheet(char, output_path, image_bytes=image_data)
            with open(output_path, "rb") as f:
                pdf_bytes = f.read()
            st.success("Character sheet generated!")
            st.download_button(
                label="Download Character Sheet PDF",
                data=pdf_bytes,
                file_name=f"{char_name or 'character'}_sheet_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf",
            )
        except Exception as e:
            st.error(f"Error generating PDF: {e}")
        finally:
            if os.path.exists(output_path):
                os.unlink(output_path)

with btn_col2:
    if st.button("Save Character (.json)", use_container_width=True):
        char = _build_character()
        json_str = character_to_json(char, image_bytes=st.session_state.get("_loaded_image_bytes"))
        st.download_button(
            label="Download Character JSON",
            data=json_str,
            file_name=f"{char_name or 'character'}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
        )

# --- Disclaimer ---
st.divider()
st.caption(
    "This is unofficial Fan Content permitted under the "
    "[Fan Content Policy](https://company.wizards.com/en/legal/fancontentpolicy). "
    "Not approved/endorsed by Wizards of the Coast. Portions of the materials used are "
    "property of Wizards of the Coast. \u00a9 Wizards of the Coast LLC."
)