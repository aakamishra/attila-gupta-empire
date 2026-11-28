<p align="center">
  <img src="release/gupta_mod.png" alt="Gupta Empire (395 CE) Total War: Attila Modification" width="320" />
</p>

<h1 align="center">Gupta Empire (395 CE): Western Frontier Expedition</h1>

<p align="center">
  <strong>Playable Subculture, Nagara Shikhara Settlement Architecture, 21-Unit <em>Chaturanga</em> and <em>Nau-Bala</em> Roster, 48-Node Technology Tree, and Hinduism System for <em>Total War: Attila</em></strong>
</p>

<p align="center">
  <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3846996036"><strong>Subscribe on Steam Workshop</strong></a> &nbsp;|&nbsp;
  <a href="HISTORICAL_NOTES.md"><strong>Read the Historical and Epigraphic Notes (HISTORICAL_NOTES.md)</strong></a>
</p>

---

## Abstract

This modification implements the Gupta Empire (`att_fact_makran`) under Maharajadhiraja Chandragupta II Vikramaditya as a playable Grand Campaign and Custom Battle faction for *Total War: Attila*. All architectural, religious, military, and administrative entries are isolated within an independent subculture (`att_sub_cult_eastern_gupta`) so that vanilla Sassanid factions, cities, and presets remain unaffected.

Because the base Grand Campaign map ends in Gedrosia (Makran: Pura, Harmosia, and Phra), the campaign is framed as Chandragupta II's western frontier expedition (*Pashchima Skandhavara*), concurrent with the Gupta campaigns against the Western Kshatrapas of Gujarat and Malwa (c. 388-409 CE). Field and ministerial leadership are assigned to two historical figures documented in Chandragupta II's western inscriptions: Mahasenapati Amrakardava (Sanchi stone inscription, 412/413 CE) and Minister Virasena (Udayagiri cave inscription, c. 401 CE). No DLC is required.

---

## In-Engine Visual Documentation (DirectX 11)

### Campaign Map, Trade, Diplomacy, and Technology

| Fig. 1. Strategic Map and Monsoon Trade Route | Fig. 2. Pura and Maritime Trade Revenue |
| :---: | :---: |
| ![Strategic Campaign Map](docs/images/gameplay_strategic_map_monsoon_route.jpg) | ![Pura Trade Route Breakdown](docs/images/gameplay_pura_trade_route.jpg) |
| *Expanded western frontier (Makran, Khwarasan, Oman), Gupta Heartland, Barygaza, and dashed Monsoon Trade Route* | *Garudadhvaja general standard at Pura with live maritime trade-route breakdown (Gupta Empire, Aksum, Sassanids, Mazun, Himyar)* |

| Fig. 3. Forty-Eight-Node Technology Tree | Fig. 4. Indian Ocean Diplomacy and Trade |
| :---: | :---: |
| ![48-Node Sanskrit Technology Tree](docs/images/gameplay_tech_tree_48_nodes.jpg) | ![Diplomacy Screen with Mazun](docs/images/gameplay_diplomacy_indian_ocean.jpg) |
| *Military (Chaturanga Warfare) and Civic (Dharma and Statecraft) trees showing Kumaramatya Administration* | *Diplomatic view of Mahasenapati Amrakardava, Hinduism icon, Arabian Sea parchment map, and trade goods* |

| Fig. 5. Scripted Early-Campaign Event | Fig. 6. Makran Provincial Management and Edicts |
| :---: | :---: |
| ![Western Expedition Event](docs/images/gameplay_event_western_expedition.jpg) | ![Dharma-Vijaya Provincial Edict](docs/images/gameplay_dharma_vijaya_edict.jpg) |
| *Mahasenapati Amrakardava's Western Expedition incident with custom event artwork and turn feed* | *Makran settlement panel illustrating the Dharma-Vijaya edict (+4 Public order, +4 Hinduism)* |

### Live Field and Siege Engagements

| Fig. 7. Garrison Deployment Before the Nagara Shikhara | Fig. 8. Indian War Elephants and Chaturanga Line |
| :---: | :---: |
| ![Garrison Ranks Before Shikhara](docs/images/gameplay_shikhara_garrison_ranks.jpg) | ![War Elephants Marching](docs/images/gameplay_war_elephants_march.jpg) |
| *Gupta troops arrayed at dusk before the 24 m red-sandstone Nagara Shikhara sanctum and saffron banner* | *Armoured Mahout and Indian War Elephants advancing alongside Chaturanga infantry in field battle* |

| Fig. 9. Active Harbor Siege Defense at Harmosia | Fig. 10. Urban Street Combat Beneath the Temple Spire |
| :---: | :---: |
| ![Harmosia Siege Defense](docs/images/gameplay_harmosia_siege_defense.jpg) | ![Urban Street Melee](docs/images/gameplay_street_melee_shikhara.jpg) |
| *Defense of fortified Harmosia with Gupta Dhanurdhara selected, custom radar map, and 20-unit garrison HUD* | *Close-quarters spear and shield fighting in red-sandstone city streets beneath the Nagara Shikhara spire* |

### Settlement Architecture, Statuary, and Unit Roster

| Fig. 11. Fortified Gupta Citadel (`Pura` / Conquered Cities) | Fig. 12. Unwalled Gupta Temple Town (`Phra`, Tiers 1-3) |
| :---: | :---: |
| ![Fortified Gupta Citadel](docs/images/campaign_conquered_citadel.jpg) | ![Unwalled Gupta Temple Town](docs/images/campaign_phra_minor.jpg) |
| *Red-sandstone fortifications and central 24 m Nagara Shikhara inner sanctum* | *Hillside sandstone temples, Vaishnava plazas, and Nagara Shikhara spire* |

| Fig. 13. Fortified Harbor (`Harmosia`, Large Port) | Fig. 14. Custom Battle Interface and Tactical Radar |
| :---: | :---: |
| ![Harmosia Fortified Harbor](docs/images/harmosia_large_port.jpg) | ![Live Battle HUD](docs/images/custom_pura_hud.jpg) |
| *Coastal Gupta fortifications and Arabian Sea harbor approaches* | *Full-height unit cards, regenerated radar maps, and Chaturanga deployment* |

| Fig. 15. 21-Unit Land and Naval Card Set | Fig. 16. Vaishnava and Garuda City Statuary |
| :---: | :---: |
| ![All Gupta Unit Cards](docs/images/gupta_unit_cards_showcase.png) | ![Vishnu and Garuda Statues](docs/images/gupta_vishnu_statues.png) |
| *Fourteen land units and seven Nau-Bala Indian Ocean vessels* | *Sculpted granite Vaishnava statues replacing Zoroastrian reliefs* |

---

## Scope of the Modification

### Subculture, Battle Maps, and Settlement Conversion
All settlement geometry and textures are assigned to `att_sub_cult_eastern_gupta`. Twelve custom battle tiles (`gupta_city_a`, `gupta_city_b`, `gupta_port_a`, and `gupta_port_b` across minor, small, and medium tiers) replace Sassanid brick architecture with red sandstone and golden-ochre stonework, a central 24 m *Nagara Shikhara* inner temple sanctum with flanking arrow towers, Vaishnava and Garuda granite statuary, and regenerated tactical radar maps.

On the campaign map, a dedicated primary settlement chain (*Small Nagara* through *Imperial Mahanagara* for provincial capitals; *Grama* through *Fortified Town* for minor towns) embeds 3D *Nagara Shikhara* models directly into Gupta cities and enables native conversion of conquered foreign settlements. Converted settlements adopt Gupta campaign and battle visuals across the map, including Ctesiphon, while Rome, Constantinople, and Ravenna retain their individual historical battle maps. Six presets are available in Custom Battle with functional Small and Large size switching: *Pura (Gupta Citadel)*, *Sindhu River City (Gupta)*, *Harmosia (Gupta Port)*, *Barygaza (Gupta Coast)*, *Phra Temple Town (Gupta)*, and *Harmosia Harbour (Gupta Town)*.

### Chaturanga Land Roster and Nau-Bala Fleet (21 Units)
- **Land Forces (14 units):** *Forest Levy Spearmen*, *Deccan Highland Skirmishers*, *Gujarat Shield Bearers*, *Gupta Dhanurdhara*, *Sindhu Light Cavalry*, *Khandadhara*, *Nistrimsha Skirmishers*, *Ashvarohi*, *Kunta Heavy Spearmen* (T3-T4 upgrade from Gujarat Shield Bearers via *Skandhavara Fortress Camps*), *Royal Khadgadhara*, *Chhurika Infiltrators*, *Sikhardhara*, *Mahout and Indian War Elephants*, and *Vira Champions*.
- **Nau-Bala Naval Vessels (7 ships):** *Coastal Levy Dhow*, *Dhanurdhara War-Dhow*, *Saurashtra Raider*, *Gujarat Heavy Boarding Galley*, *Sikhardhara Fire-Ship*, *Barygaza Siege-Barge*, and *Royal Mandira Flagship*.
- **Garrisons:** All settlement and port garrisons across Gupta tiers are populated from the Gupta roster.

### Religion, Civic Buildings, Court Offices, and Technologies
- **Hinduism (`att_rel_hinduism`):** Custom state religion with four provincial edicts (*Dharma-Vijaya*, *Shreni Guild Charter*, *Chaturanga Muster*, *Vidyapeetha Patronage*) and branching Tier-3 temples (*Temple of Vishnu*, *Temple of Shiva*, *Hindu Vihara*), plus Pushkarini temple-tank growth and seventy localized civic, military, water, and harbor buildings.
- **Harmosia Maritime Trade Route:** Models monsoon commerce from Barygaza to Harmosia through active sea trade lanes and maritime tariff bonuses that cease if Harmosia is blockaded or captured.
- **48-Node Technology Tree:** Twenty-four civic technologies (*Dharma and Statecraft*) and twenty-four military technologies (*Chaturanga Warfare*) derived from Gupta inscriptions, coinage, and classical treatises, wired to full Eastern tier milestone modules.
- **Imperial Court and Family Tree:** Four-member starting royal household, epigraphic court titles (*Maharajadhiraja*, *Kumaramatya*, *Bhandagaradhikrita*, *Mahabaladhikrita*, *Mahashvapati*, *Mahadandanayaka*, *Mahasenapati*), localized agents (*Acharya*, *Guptachara*, *Yoddha Champion*), thirty-four historical character names, fifty-nine army and navy legacy names, custom *Garudadhvaja* heraldry, and scripted early-campaign events.

Full primary-source citations and methodological notes are documented in [HISTORICAL_NOTES.md](HISTORICAL_NOTES.md).

---

## Installation and Compatibility

To play the compiled modification, subscribe on the [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3846996036) (Workshop ID `3846996036`) or place `gupta_mod.pack` inside `Total War Attila\data\`, enable it in the Mod Manager, and start a new Grand Campaign as Gupta Empire (or select any of the six Gupta maps in Custom Battle).

| Parameter | Details |
| :--- | :--- |
| **DLC Required** | None (base *Total War: Attila* only) |
| **Save-Game Compatibility** | Requires a new Grand Campaign (custom `startpos.esf`) |
| **Incompatible Mods** | Overhauls modifying `startpos.esf`, `tile_map.tiles`, or `tile_upgrades.xml` (*Fall of the Eagles*, *Medieval Kingdoms 1212 AD*, *Radious*, *Terminus Total War*) |
| **Compatible Mods** | Camera, lighting/reshade, blood and gore, and UI-scaling mods |

---

## Repository Structure and Build Pipeline

This repository tracks human-readable source tables, scripts, XML definitions, original UI artwork, build scripts, and DirectX 11 documentation screenshots. Compiled archives and vanilla-derived binary assets (`.pack`, `tile_map.tiles`, `settlement_*` tiles, `rigidmodels/`, `startpos.esf`, `vanilla_ref/`) are excluded via `.gitignore`.

```text
gupta_mod/
├── db/                  # RPFM-schema TSV database tables (prefixed gupta_*)
├── text/db/             # Localization TSVs (!gupta_*.loc.tsv)
├── campaigns/           # Grand Campaign Lua scripts (startpos.esf built locally)
├── variantmeshes/       # Kitbashed .variantmeshdefinition XMLs
├── terrain/             # tile_upgrades.xml routing (tile_map.tiles and tiles built locally)
├── ui/                  # Garudadhvaja flags, unit cards, temple icons, and religion UI assets
├── tools/               # PowerShell and Python build, validation, 3D city, and staging scripts
├── release/             # Steam Workshop thumbnail, BBCode copy, ordered gallery screenshots, and VDF
├── docs/images/         # DirectX 11 gameplay and architectural figures (Figs. 1-16)
└── HISTORICAL_NOTES.md  # Primary-source and epigraphic commentary
```

Building from source requires a local Windows installation of *Total War: Attila*, Python 3, and RPFM's `schema_att.ron`:

| Script | Function |
| :--- | :--- |
| `.\tools\validate_tsv.ps1` | Checks column counts, data types, and RPFM headers across all DB and LOC TSV tables |
| `.\tools\build_pack.ps1 -Profile Full` | Compiles all TSV tables and assets into PFH4 `gupta_mod.pack`, verifies lossless round-trip, and installs to `Total War Attila\data\` |
| `.\tools\stage_workshop_release.ps1` | Validates tables, builds the 512x512 thumbnail (`gupta_mod.png`), stages `release\stage\gupta_mod.pack`, and verifies Workshop file limits |
| `.\tools\test_campaign_e2e.ps1` | Runs an automated Turn 1 to Turn 2 Grand Campaign load, end-turn, and auto-save verification |

---

## Media

- **Steam Workshop:** [Gupta Empire (395 CE): Western Frontier Expedition](https://steamcommunity.com/sharedfiles/filedetails/?id=3846996036)
- **TWCenter:** [Release Thread: Gupta Empire (395 CE): Western Frontier Expedition](https://www.twcenter.net/threads/release-gupta-empire-395-ce-western-frontier-expedition.824978/)
- **r/historicaltotalwar:** [Gupta Empire (395 CE) for Total War: Attila](https://www.reddit.com/r/historicaltotalwar/comments/1y77s43/gupta_empire_395_ce_for_total_war_attila/)
- **r/IndianHistory:** [Modeling the 395 CE Gupta Empire in Total War: Attila](https://www.reddit.com/r/IndianHistory/comments/1y78hbl/modeling_the_395_ce_gupta_empire_in_total_war/)

---

## Licensing, Methodological Note, and Contributions

*Total War: Attila* and its base assets remain the property of Creative Assembly and SEGA. This repository contains original mod tables, scripts, documentation, and custom artwork without redistributing vanilla archives.

**Methodological note:** This modification represents fourth-century Gupta military, architectural, and commercial institutions strictly for historical strategy gameplay; depiction of late antique empires does not endorse the social hierarchies or inequalities of the period.

**AI disclosure:** Parts of the codebase, table-generation tooling, and build scripts in this repository were authored with Google Antigravity (AGY), and custom 2D artwork (unit cards, character portraits, building and religion icons, heraldry, event illustrations, and the Workshop thumbnail) was created using Gemini Imagen.

Bug reports, historical corrections, and localization contributions may be submitted via GitHub Issues or Pull Requests.
