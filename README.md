<div align="center">

<img src="Art/Source/TrentDawnOfManPainted.png" alt="Trent presiding over Una Court beside a roaring hearth" width="640">

# 👑 Una Court Civilizations

**Nine playable Trent civilizations**

Loyal companions, stolen armies, questionable serenades, library exile, missing phones and remarkably generous Centrelink payments.

**Civilization V: Brave New World** · **Community Patch v151** · **Version 3** · **Single player / Windows**

[Choose your Trent](#civilization-roster) · [Install](#installation) · [Compatibility](#compatibility) · [Development](#development)

</div>

---

<a id="civilization-guides"></a>

## Civilization roster

Select a civilization for its illustrated guide to its unique ability, units and buildings. All nine are human-playable. The AI opponent column shows which can be selected as opponents.

| Civilization | Playstyle | Signature ability | Unique content | AI opponent |
| :--- | :--- | :--- | :--- | :---: |
| 🐕 <a id="freehold"></a> **[Freehold of Una Court](docs/civilizations/freehold.md)** | Companions & empire growth | Era-scaled city bonuses; adjacent Buddy doubles the bonuses and Trentrouls' strength. Possess nearby enemies. | **Trentrouls** hero · **Buddy** companion · **Centrelink** (Bank) | — |
| 🔴 <a id="dominion"></a> **[Dominion of Una Court](docs/civilizations/dominion.md)** | Aggression & risky exchanges | Body Swap lends an enemy Trentrouls' original body. Active swaps double city bonuses and grant Golden Age Points. | **Trentrouls** hero · **Centrelink** (Bank) | — |
| 🌀 <a id="ultimate-possession"></a> **[Ultimate Possession](docs/civilizations/ultimate-possession.md)** | Army control & tactical warfare | Possess **1–8 enemy or Barbarian units** near friendly cities and military units, with capacity increasing by era. | **Golden Retriever** (Scout) · **Centrelink** (Bank) · **3 Una Court** National Wonder | — |
| 🎵 <a id="soft-kitty"></a> **[Soft Kitty Serenader](docs/civilizations/soft-kitty.md)** | Culture, Tourism & diplomacy | Sing to peaceful rivals for Culture, targeted Tourism and allied city-state influence; unfriendly audiences can cause backlash. | **Hopeless Romantic** (Great Musician) · **Comfort Room** (Opera House) | ✓ |
| 📚 <a id="library-exile"></a> **[Library Exile](docs/civilizations/library-exile.md)** | Tall Science & Culture | Hostile majors strengthen School Libraries. Your first friend becomes the permanent Visitor, rewarding renewed friendship. | **iPad Reader** (Great Writer) · **School Library** (Library) | ✓ |
| 📱 <a id="phone-stealer"></a> **[Phone Stealer](docs/civilizations/phone-stealer.md)** | Espionage & Capital growth | Spies steal one Phone per rival; the Stash supplies Science, Gold, Culture and Happiness at a diplomatic cost. | **Una Court Butler** (Worker) · **Centrelink** (Bank) | ✓ |
| 👑 <a id="princedom"></a> **[Princedom of Una Court](Princedom/README.md)** | Hero progression & tactical mastery | Develop Possession and Body Swap independently through **12 mastery stacks each**. One original body, one life. | **Trent Steinhauer** hero · **Fanfic Monument** (Monument) | ✓ |
| 💰 <a id="wealthy"></a> **[Wealthy of Una Court](docs/civilizations/wealthy.md)** | Gold, infrastructure & city-state alliances | Audit wealthy rivals for real Gold transfers, enjoy doubled Centrelink benefits and collect an era-scaled luxury allowance. | **Enhanced Centrelink** (Bank) · **3 Una Court** (Palace) | — |
| 🍽️ <a id="household"></a> **[Sovereign Household of Trent](docs/civilizations/household.md)** | Military preservation, defense & growth | **Dinnertime!** recalls eligible units to the Capital, heals them and pauses their active duties through the feast. | **Centrelink** (Bank) · **The Dining Table!** (Granary) | ✓ |

### Your opening army

| Civilizations | Opening units | Special defeat condition |
| :--- | :--- | :--- |
| Freehold & Dominion | Settler + their own **Trentrouls** in place of a Warrior | The original Trentrouls body's death collapses the empire. In Dominion, this includes death during enemy control. |
| Princedom | Settler + **Trent Steinhauer** in place of a Warrior | Trent's original body's death collapses the empire. Normal upgrades preserve his identity. |
| Ultimate Possession, Soft Kitty, Library Exile, Phone Stealer, Wealthy & Household | Normal Settler + Warrior | No irreplaceable hero or special collapse mechanic. |

> **Choose carefully:** borrowed bodies are expendable. The original bodies of Freehold, Dominion and Princedom heroes are not.

## Installation

Requires **Civilization V: Brave New World on Windows** and the **Community Patch DLL**. The manifest requires Community Patch v151 or later; the documented implementation baseline is **v151**. Full Vox Populi is not required; see [compatibility](#compatibility) before using the complete overhaul.

1. Install and enable the Community Patch.
2. From this repository's root, run the following with **Python 3.9+**:

   ```powershell
   python Tools/package_mod.py --package
   ```

3. Copy the generated **`Build/Una Court Civilizations (v 3)`** folder into your Civilization V user folder's **`MODS`** directory, usually:

   ```text
   Documents\My Games\Sid Meier's Civilization 5\MODS\
   ```

4. In the game's Mods menu, enable **The Freehold of Una Court (v 3)**. This retained mod name contains **all nine** civilizations.
5. Start a **new game** and select your Trent. Avoid enabling a second installed copy of the collection.

**ModBuddy alternative:** open `UnaCourt.civ5proj` and choose **Build → Build Solution**. ModBuddy is optional; plain-file packaging uses only Python's standard library. Pillow and Lupa are development dependencies, not requirements for packaging or playing.

The version stays fixed at **3**, so new builds replace the existing mod folder. Existing saves without a civilization's database entries are unsupported.

## Compatibility

| Area | Current support |
| :--- | :--- |
| **Ruleset** | Brave New World + Community Patch; v151 is the documented baseline. Soft Kitty also has database validation against Community Patch 5.4.2. |
| **Full Vox Populi** | Not fully verified. Wealthy's Happiness implementation specifically targets CP-only behavior. |
| **Game modes** | Windows single player. Multiplayer, hotseat and Mac are disabled in the manifest. |
| **Saves** | Start a new game when adding these civilizations. Scripted cooldowns and civilization state persist through saves; engine playtesting remains pending where noted. |
| **Other mods** | Specialized units may store private state outside a unit or key it by UnitID; generic ownership transfer cannot preserve all such external state. |
| **Release status** | Alpha. Automated checks cover database, assets and mocked Lua behavior; in-game layout, pathfinding and interactions with other mods still need playtesting. |

### Interface and ownership transfers

The shared right-side panel switches between Freehold Possession, Dominion Body Swap and Ultimate Mass Possession. Ultimate adds multi-selection, capacity/cooldown previews, active-unit tracking and unit/capital finders. Soft Kitty, Phone Stealer and Princedom have their own civilization-specific panels. Panels hide in city view and do not replace core TopPanel, UnitPanel, CityView, Community Patch or EUI contexts.

The original three possession systems temporarily normalize unit ownership while saving, then restore active effects after saving or gameplay initialization on load. Dominion restores remaining duration, cooldown and unit state, including movement, damage, experience, level, name, promotions and attached ScriptData. Princedom has its own persistent ownership system, described in its [guide](Princedom/README.md).

The collection uses base-game unit models with custom emblems and leader art. The first four civilizations share Una Court's location map; later variants use dedicated or framed court maps.

## Development

### Repository map

| Path | Contents |
| :--- | :--- |
| [`Art/`](Art/) | Icon atlases, leader scenes, previews and retained source artwork/prompts |
| [`docs/civilizations/`](docs/civilizations/) | Illustrated player guides and documentation artwork |
| [`SQL/`](SQL/) | Seven civilizations' definitions, inheritance, scaling and English text |
| [`Lua/`](Lua/) | Possession, companion auras, songs, exile, Phone missions, audits, AI and save state |
| [`UI/`](UI/) | Shared possession panel and isolated song / Phone Stash panels |
| [`Princedom/`](Princedom/) | Princedom's isolated SQL, Lua, UI, art, documentation and engine checklist |
| [`Tools/`](Tools/) | Packaging, reproducible art/inheritance builders and validators |
| [`CHANGELOG.md`](CHANGELOG.md) · [`PATCHNOTES.md`](PATCHNOTES.md) | Detailed change history and release notes |

<details>
<summary><strong>🛠 Validation commands and playtesting</strong></summary>

Run commands from the repository root. Packaging needs only Python 3.9+; art tools use **Pillow**, and gameplay tests use **Lupa / Lua 5.1**, with local dependencies in `.modbuddy/test-deps`. Phone Stealer's documented test setup uses Python 3.12. Database validators need the appropriate installed Community Patch baseline or debug database; inspect each tool's arguments before running on another installation.

| Area | Database / asset validation | Gameplay tests |
| :--- | :--- | :--- |
| Shared possession safety | `python Tools/validate_mod.py` | `python Tools/test_possession_safety.py` |
| Soft Kitty | `python Tools/validate_soft_kitty.py` | `python Tools/test_soft_kitty.py` |
| Library Exile | `python Tools/validate_library_exile.py` | `python Tools/test_library_exile.py` |
| Phone Stealer | `python Tools/validate_phone_stealer.py` | `python Tools/test_phone_stealer.py` |
| Princedom | `python Tools/validate_princedom.py` | `python Tools/test_princedom.py` |
| Wealthy | `python Tools/validate_wealthy.py` | `python Tools/test_wealthy.py` |
| Household | `python Tools/validate_mummys_boy.py` | `python Tools/test_mummys_boy.py` |

**Reproducible assets:** `Tools/build_soft_kitty_art.py`, `Tools/build_library_exile_art.py`, `Tools/build_phone_stealer_art.py`, `Tools/build_princedom_art.py` and `Tools/build_wealthy_art.py` rebuild their respective artwork. Source images and prompts are retained in `Art/Source/`; Princedom's guide documents its reused artwork and generated glyphs. Corresponding inheritance builders are also in `Tools/`.

**Wealthy inheritance:** `python Tools/build_wealthy_inheritance.py --check` checks exact regeneration against the CP v151 contract in `Tools/wealthy_schema.json`. `python Tools/test_wealthy_inheritance.py` checks schema failures and reproducibility. The builder and `validate_wealthy.py` accept `--baseline-db`, `--cp-root` and `--game-assets` for explicit read-only inputs.

**Wealthy persistence:** `Modding.OpenSaveData` stores the last processed turn, next audit, two donor IDs and remaining installments under `TRENT_WEALTHY_V1_` keys. Only Trent's `PlayerDoTurn` advances transfers. Initialization/load cleans stale buildings; era/capture callbacks reconcile Palace tiers without levying Gold. Routine reconciliation is limited to Wealthy cities, with capture/gift/liberation cleaning the affected city. Unfinished installments survive a callback gap beyond the next audit date. See [WEALTHY_TESTING.md](WEALTHY_TESTING.md) for source evidence and CP-only Happiness caveats.

### In-game smoke tests

For every civilization, begin a **new game**, check selection/Civilopedia icons and opening units, exercise its ability, save/reload through active effects and cooldowns, and inspect **Lua.log** and **Database.log**.

- **Soft Kitty:** meet a major, preview and confirm a song, test backlash/recovery, use an adjacent Hopeless Romantic, create a Great Work and verify Comfort Room bonuses. Open/close city view to check panel isolation.
- **Library Exile:** build a School Library and station a Reader inside. Confirm a rival both denouncing and at war counts once; test three hostile majors and reconciliation. Let the first friendship expire, befriend someone else, then renew the original Visitor. Test Great Work and Political Treatise actions.
- **Phone Stealer:** establish a Spy in a foreign Capital, complete a scaled mission, verify Capital yields and the victim's opinion, then save/reload with a held Phone and an active mission. Return a Phone, check protection, and test Butler capture by both rivals and Barbarians.
- **Princedom:** follow the [engine checklist](Princedom/TESTING.md) and [CP v151 limitations](Princedom/CP151_NOTES.md), including identity across upgrades, both masteries and original-body death.
- **Wealthy:** follow the [audit, Palace and save/load checklist](WEALTHY_TESTING.md). Automated scenarios do not replace the pending engine checks.

Refresh the registered manifest after changing game files with `python Tools/package_mod.py`; use `--package` to also produce an installable folder.

</details>

---

<p align="center"><em>Long live Una Court. Keep an eye on your phone.</em></p>
