# D&D 5e Character Sheet Generator

A web app that lets you fill in your D&D character info through a form and generates an official-looking 3-page character sheet PDF.

## What It Does

- Fill in character details through an easy browser form (3 tabs: Stats, Backstory, Spellcasting)
- Upload a character image that gets placed on page 2
- Auto-calculates ability modifiers, saving throws, skill bonuses, passive perception, and initiative
- Generates a filled-in official D&D 5e character sheet PDF (all 3 pages)
- Save/load characters as JSON files (includes image)
- Import an existing filled character sheet PDF back into the form for editing

## Setup

### Prerequisites

- Python 3.11+ (project uses 3.11.13 via asdf)

### Install

```bash
cd DnD
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run

```bash
source .venv/bin/activate
streamlit run app.py
```

Opens at **http://localhost:8501**.

## How to Use

1. Open http://localhost:8501
2. Fill in character info across the 3 tabs:
   - **Stats & Combat** — name, class, ability scores, skills, weapons, equipment
   - **Backstory & Appearance** — upload a character image, physical details, backstory
   - **Spellcasting** — spellcasting class, cantrips, spells by level (1-9)
3. Click **Generate Character Sheet PDF** to create and download the sheet
4. Click **Save Character (.json)** to save for later editing
5. Use the sidebar **Load** uploader to reload a `.json` save or import a filled `.pdf`

## Project Structure

```
DnD/
├── app.py              # Streamlit web UI
├── models.py           # Character data model
├── pdf_filler.py       # Character → PDF field mapping + generation
├── character_io.py     # Save/load (JSON export, JSON import, PDF import)
├── templates/
│   └── 5e_sheet_fillable.pdf   # WotC fillable character sheet template
├── requirements.txt
├── .tool-versions      # asdf python version
├── .gitignore
├── DEPLOY.md           # How to deploy to Streamlit Community Cloud
└── README.md
```

## Architecture & File Guide

### How data flows

```
User fills form (app.py)
        │
        ▼
Character dataclass (models.py)
        │
        ├──► PDF generation (pdf_filler.py) ──► filled 3-page PDF
        │
        └──► JSON export (character_io.py) ──► .json save file
```

```
.json or .pdf file uploaded (app.py sidebar)
        │
        ▼
character_io.py parses it ──► flat dict of session_state keys
        │
        ▼
st.session_state populated ──► form fields auto-fill on rerun
```

### `models.py` — Character Data Model

Defines the `Character` dataclass and supporting types (`AbilityScores`, `Weapon`, `SpellSlots`).

**When to edit:**
- Adding a new character field (e.g. subclass, multiclass)
- Changing how ability modifiers are calculated

**Key details:**
- Ability scores are `Optional[int]` — `None` means "not set" (left blank in the form)
- `AbilityScores.modifier()` returns `None` when the score is `None`
- Spells are stored as `list[tuple[str, bool]]` — `(spell_name, is_prepared)`
- `spell_slots` is a `dict[int, SpellSlots]` keyed by spell level 1-9

### `pdf_filler.py` — PDF Generation

Maps `Character` fields to the PDF template's form field names and generates the filled PDF.

**When to edit:**
- A PDF field isn't populating (check the field name mapping — the WotC template has inconsistent naming, some fields have trailing spaces)
- Adding a new field to the PDF output
- Changing the character image position or sizing

**Key details:**
- `build_field_data(char)` → `dict[str, str]` — maps character data to PDF text field names
- `build_checkbox_data(char)` → `dict[str, bool]` — maps proficiencies to PDF checkbox names
- `fill_character_sheet(char, output_path, image_bytes=None)` — orchestrates the full PDF generation
- All text fields use auto-fit font (size 0 + `/NeedAppearances`) so long text shrinks to fit
- Character image is stamped onto page 2 using a reportlab overlay

**PDF field name gotchas:**
Some field names in the WotC template have trailing spaces. The field name audit script (below) catches these. Known fields with trailing spaces:
`Race `, `DEXmod `, `Deception `, `History `, `Investigation `, `Perception `,
`PersonalityTraits `, `Stealth `, `Wpn2 AtkBonus `, `Wpn2 Damage `,
`Wpn3 AtkBonus  ` (double space), `Wpn3 Damage `

**Useful: audit field names against the PDF template:**
```bash
source .venv/bin/activate
python3 -c "
from pypdf import PdfReader
reader = PdfReader('templates/5e_sheet_fillable.pdf')
fields = reader.get_fields()
for name in sorted(fields.keys()):
    if name != name.strip():
        print(repr(name))
"
```

**Useful: verify all code field names match the PDF:**
```bash
source .venv/bin/activate
python3 -c "
import re
from pypdf import PdfReader
reader = PdfReader('templates/5e_sheet_fillable.pdf')
actual = set(reader.get_fields().keys())
with open('pdf_filler.py') as f:
    used = set(re.findall(r'data\[\"([^\"]+)\"\]', f.read()))
missing = used - actual
print('Mismatched:' if missing else 'All match!')
for m in sorted(missing):
    print(f'  {m!r}')
"
```

### `character_io.py` — Save / Load

Handles serializing characters to JSON, deserializing from JSON, and importing from filled PDFs.

**When to edit:**
- Adding a new field (must update `character_to_dict`, `character_from_json`, and `character_from_pdf`)
- Changing how a field is stored in JSON

**Key details:**
- `character_to_json(char, image_bytes=None)` — serializes to JSON string; image is base64-encoded
- `character_from_json(json_str)` → `dict` — returns a flat dict of `session_state` keys/values
- `character_from_pdf(pdf_bytes)` → `dict` — reads PDF form fields back; uses a stripped-name lookup to handle trailing spaces automatically
- Image round-trip works with JSON only (images can't be extracted from filled PDFs)

### `app.py` — Streamlit UI

The main application file. Defines the form layout, sidebar save/load, and PDF generation button.

**When to edit:**
- Changing the form layout (adding/removing/reordering fields)
- Adding new UI features (e.g. a "clear form" button)
- Changing how save/load works in the sidebar

**Key details:**
- Every form widget has a `key=` parameter that matches the session_state keys used by `character_io.py` — this is how loading works (set session_state, then `st.rerun()`)
- The `_build_character()` helper assembles a `Character` from current widget values
- Character image bytes are stored in `st.session_state["_loaded_image_bytes"]` so they persist across both file upload and JSON load
- Alignment uses a selectbox — loaded values must match one of the `ALIGNMENT_OPTIONS` strings exactly

## Adding a New Character Field

Checklist for adding a new field end-to-end:

1. **`models.py`** — add the field to the `Character` dataclass
2. **`app.py`** — add a widget with a unique `key=` parameter
3. **`app.py`** — pass the value in `_build_character()`
4. **`pdf_filler.py`** — map it in `build_field_data()` (check the exact PDF field name!)
5. **`character_io.py`** — add it to `character_to_dict()`, `character_from_json()`, and `character_from_pdf()`

## Testing

### Run all tests

```bash
source .venv/bin/activate
pytest tests/ -v
```

### Run a single test file

```bash
pytest tests/test_models.py -v
pytest tests/test_roundtrip.py -v
```

### Run a single test class

```bash
pytest tests/test_models.py::TestAbilityModifiers -v
```

### Run a single test

```bash
pytest tests/test_roundtrip.py::TestJsonRoundTrip::test_spells -v
```

### Run tests matching a keyword

```bash
# Run all tests with "weapon" in the name
pytest tests/ -v -k weapon

# Run all tests with "roundtrip" in the name
pytest tests/ -v -k roundtrip
```

### Test files

| File | What it covers |
|------|---------------|
| `test_models.py` | Ability modifier math, None handling, edge cases |
| `test_pdf_fields.py` | All code field names match the PDF template, trailing space audit |
| `test_pdf_generation.py` | Fill a character → verify every field in the output PDF |
| `test_roundtrip.py` | JSON round-trip and PDF round-trip preserve all data |

### Debugging tests

**Drop into the debugger on failure:**

```bash
# Opens pdb at the point of failure
pytest tests/ --pdb

# Same, but only for the first failure then stop
pytest tests/ --pdb -x
```

**Set a breakpoint in test code:**

Add `breakpoint()` anywhere in a test (or in the app code) and run with `-s`:

```python
def test_something():
    char = _make_test_character()
    breakpoint()  # drops into pdb here
    state = character_from_json(character_to_json(char))
    assert state["char_name"] == "Test Hero"
```

```bash
# -s disables output capture so pdb can interact with your terminal
pytest tests/test_roundtrip.py::TestJsonRoundTrip::test_something -s
```

**Common pdb commands once in the debugger:**

| Command | What it does |
|---------|-------------|
| `n` | Execute next line |
| `s` | Step into function call |
| `c` | Continue to next breakpoint |
| `p variable` | Print a variable |
| `pp variable` | Pretty-print a variable |
| `l` | Show code around current line |
| `q` | Quit debugger |

**PyCharm debugger:**

If using PyCharm, you can also right-click any test and select "Debug" to use the visual debugger with breakpoints set in the gutter.

### Useful pytest flags

| Flag | What it does |
|------|-------------|
| `-v` | Verbose — show each test name and result |
| `-x` | Stop on first failure |
| `-s` | Show print output (needed for `breakpoint()`) |
| `--pdb` | Drop into debugger on failure |
| `-k "keyword"` | Only run tests matching keyword |
| `--tb=short` | Shorter tracebacks |
| `--tb=no` | No tracebacks (just pass/fail) |

## Auto-Calculated Fields

You only need to enter ability scores and check proficiency boxes. The app calculates:

| Field | Formula |
|-------|---------|
| Ability Modifiers | (score - 10) / 2 |
| Saving Throws | ability mod + proficiency bonus (if proficient) |
| Skill Bonuses | ability mod + proficiency bonus (if proficient) |
| Passive Perception | 10 + WIS mod + proficiency bonus (if proficient) |
| Initiative | DEX modifier (if left blank) |

## Dependencies

| Package | Purpose |
|---------|---------|
| **streamlit** | Web form UI (pure Python, no HTML/CSS needed) |
| **pypdf** | Read/write fillable PDF form fields |
| **reportlab** | Stamp character image onto page 2 of the PDF |