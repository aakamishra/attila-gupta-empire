# Gupta Empire (395 CE): Community Release Notes

Draft posts adapted for each forum, pre-filled with the live Steam Workshop URL (`https://steamcommunity.com/sharedfiles/filedetails/?id=3846996036`). Curated upload-ready images for Steam Workshop and community galleries are stored in `release/screenshots/` (`01_` through `16_`).

---

## r/totalwar (Flair: `ATTILA`, Image Gallery)

**Curated Gallery Slides (`release/screenshots/`):**
- `01_shikhara_garrison_ranks.jpg` (Gupta garrison ranks before the 24 m Nagara Shikhara sanctum at dusk)
- `02_war_elephants_march.jpg` (Armoured Indian War Elephants and Chaturanga infantry advancing in field battle)
- `03_harmosia_siege_defense.jpg` (Active harbor siege defense of Harmosia with Dhanurdhara archers and battle HUD)
- `04_street_melee_shikhara.jpg` (Urban street combat inside red-sandstone walls beneath the Nagara Shikhara spire)
- `05_strategic_map_monsoon_route.jpg` (Strategic map: expanded Gupta western frontier, Gupta Heartland, Barygaza, and Monsoon Trade Route)
- `06_tech_tree_48_nodes.jpg` (Complete 48-node Military and Civic Sanskrit technology tree)
- `07_pura_citadel_architecture.jpg` (Fortified Gupta citadel and central 24 m Nagara Shikhara sanctum)
- `08_harmosia_large_port.jpg` (Harmosia fortified coastal harbor, Large tier)
- `10_unit_cards_21_roster.png` (Complete 21-unit Chaturanga land and Nau-Bala naval card roster)
- `12_event_western_expedition.jpg` (Scripted Western Expedition opening event with custom artwork)

**Title:**
> [Release] Gupta Empire (395 CE) for Total War: Attila: independent subculture, Nagara Shikhara battle cities, 21-unit roster, and 48-tech tree

**Top-Level Comment:**
> **Steam Workshop:** https://steamcommunity.com/sharedfiles/filedetails/?id=3846996036  
> **Source & Historical Notes (GitHub):** https://github.com/aakamishra/attila-gupta-empire
>
> I have finished v1.0 of a playable Gupta Empire overhaul for *Total War: Attila* (no DLC required).
>
> **Scope and Historical Framing**
> Since Attila's vanilla map ends in Makran (Pura, Harmosia, Phra), the campaign represents Chandragupta II Vikramaditya's western frontier expedition during the Kshatrapa wars of c. 388-409 CE, led in the field by two historical officers from Gupta inscriptions: Mahasenapati Amrakardava (Sanchi, 412/413 CE) and Minister Virasena (Udayagiri, c. 401 CE). Rather than modifying Sassanid assets globally, everything runs on a separate subculture (`att_sub_cult_eastern_gupta`), so vanilla Sassanid cities, factions, and Custom Battle presets stay untouched.
>
> **Main Components**
> - **Architecture and Battle Maps:** Twelve custom battle tiles (`gupta_city_a/b`, `gupta_port_a/b` across minor, small, and medium tiers) with red-sandstone walls, a central 24 m Nagara Shikhara sanctum, Vaishnava and Garuda granite statuary, and updated radar maps. Six presets are playable in Custom Battle with working Small and Large scaling. On the campaign map, a dedicated Nagara/Grama primary settlement chain lets you convert conquered foreign cities (including Ctesiphon) into 3D Nagara Shikhara cities on both the campaign and battle maps, while Rome, Constantinople, and Ravenna keep their individual historical battle maps.
> - **Roster (21 units):** Fourteen land units (bamboo longbowmen, Gujarat Shield Bearers, Kunta Heavy Spearmen, Khandadhara, Nistrimsha Skirmishers, Chhurika Infiltrators, Ashvarohi lancers, Sikhardhara incendiary grenadiers, Indian War Elephants, Vira Champions) plus seven Nau-Bala Indian Ocean vessels, all with full-height cards and settlement garrisons.
> - **Religion, Trade, and Technologies:** Custom Hinduism religion with branching Tier-3 temples (Vishnu, Shiva, Vihara), four provincial edicts, seventy localized civic buildings, a Harmosia monsoon trade route vulnerable to naval blockade, epigraphic court offices, and a 48-node technology tree.
>
> Requires a new Grand Campaign and is incompatible with other `startpos.esf` or `tile_map.tiles` overhauls. Full primary-source and epigraphic notes are in `HISTORICAL_NOTES.md` on GitHub; feedback and bug reports are welcome.

---

## r/IndianHistory (Image Gallery)

**Curated Gallery Slides (`release/screenshots/`):**
- `05_strategic_map_monsoon_route.jpg` (Arabian Sea strategic map showing Gupta Heartland, Barygaza, and Monsoon Trade Route)
- `06_tech_tree_48_nodes.jpg` (48-node technology tree modeled on Gupta inscriptions, coinage, and classical treatises)
- `12_event_western_expedition.jpg` (Opening event for Mahasenapati Amrakardava and Minister Virasena)
- `01_shikhara_garrison_ranks.jpg` (Garrison troops before the 24 m early Nagara Shikhara sanctum)
- `02_war_elephants_march.jpg` (Indian War Elephants and Chaturanga field infantry)
- `07_pura_citadel_architecture.jpg` (Fortified Gupta city modeled on early northern Indian sandstone masonry)
- `16_vishnu_garuda_statuary.png` (Granite Vaishnava and Garuda statuary reflecting Chandragupta II's title *Paramabhagavata*)
- `10_unit_cards_21_roster.png` (21-unit Chaturanga land and Nau-Bala naval roster)

**Title:**
> Modeling the 395 CE Gupta Empire in Total War: Attila using the Allahabad, Sanchi, Udayagiri, Mehrauli, Damodarpur, and Junagadh inscriptions

**Top-Level Comment:**
> In 395 CE, when the Roman Empire split between Arcadius and Honorius, Chandragupta II Vikramaditya was conducting his western campaigns against the Western Kshatrapas of Gujarat and Malwa. Because *Total War: Attila* starts in 395 CE and its campaign map reaches Makran (Pura, Phra, and Harmosia) just west of the Indus delta, I put together a playable Gupta faction mod framed as a western frontier command (*Pashchima Skandhavara*).
>
> Most of the institutional and visual choices were pulled directly from 4th- to 5th-century epigraphy, coinage, and texts:
> - **Officers and Administration:** Field command goes to Mahasenapati Amrakardava (Sanchi stone inscription, 412/413 CE) and Minister Virasena (Udayagiri cave inscription, c. 401 CE). Court offices follow the Allahabad Pillar and Damodarpur copper-plate titles (*Kumaramatya*, *Mahadandanayaka*, *Bhandagaradhikrita*, *Mahashvapati*, *Mahasenapati*, *Nagarashreshthi*).
> - **Architecture:** Battle cities draw on early Nagara brick and sandstone masonry (Deogarh Dashavatara, Bhitargaon, Mathura), with a central Nagara Shikhara sanctum and Vaishnava/Garuda statuary reflecting Chandragupta II's title *Paramabhagavata*.
> - **Equipment and Economy:** Straight *khanda* broadswords and six-foot bamboo longbows follow Gupta gold *Suvarna Dinara* issues and Ajanta Cave 17 murals; *nistrimsha* and *chhurika* blades, *atavika* levies, and *sikhardhara* incendiary pots come from Kautilya's *Arthashastra* and Kamandaka's *Nitisara*; civic institutions and taxation reflect Faxian's 399-412 CE travelogue and the Junagadh inscription.
>
> Workshop page (no DLC required): `https://steamcommunity.com/sharedfiles/filedetails/?id=3846996036`. Any historiographical corrections or primary-source suggestions for a follow-up patch would be appreciated.

---

## Total War Modding Den Discord (`#mod-releases`)

> **[Release] Gupta Empire (395 CE): Western Frontier Expedition (Total War: Attila)**
>
> Steam Workshop: `https://steamcommunity.com/sharedfiles/filedetails/?id=3846996036`  
> Pack size: ~676 MB (`gupta_mod.pack`), no DLC required.
>
> **Technical Summary:**
> - Isolated custom subculture (`att_sub_cult_eastern_gupta`) with twelve battle tiles (`gupta_city_a/b`, `gupta_port_a/b` x `minor/small/medium`), red-sandstone architecture, 24 m Nagara Shikhara inner sanctums, Vaishnava statuary, and regenerated radar maps.
> - Dedicated primary settlement chain (`gupta_bld_city_major_1..4` and `minor_1..4`) with embedded 3D Shikhara campaign models and native conquered-city conversion. Conquered settlements (including Ctesiphon) convert on both campaign and battle maps; Rome, Constantinople, and Ravenna keep their individual historical battle maps. All eleven vanilla Sassanid Custom Battle presets remain untouched, alongside six new selectable Gupta Custom Battle presets.
> - Twenty-one units (fourteen land, seven Nau-Bala naval) scoped to `att_gupta`, full settlement garrisons, custom Hinduism religion and temple chains, seventy localized civic buildings, Harmosia monsoon trade route, four-member royal family tree, epigraphic court titles, and a 48-node technology tree.
> - **Compatibility:** Edits `startpos.esf`, `tile_map.tiles`, and `tile_upgrades.xml`. Requires a new Grand Campaign; incompatible with other startpos or terrain-tile overhauls.

---

## TWCenter Release Thread (BBCode)

```bbcode
[B][SIZE=4][Release] Gupta Empire (395 CE): Western Frontier Expedition (Total War: Attila)[/SIZE][/B]

[B]Steam Workshop:[/B] [URL="https://steamcommunity.com/sharedfiles/filedetails/?id=3846996036"]Gupta Empire (395 CE): Western Frontier Expedition[/URL]
[B]Pack Size:[/B] ~676 MB (gupta_mod.pack) | [B]DLC Required:[/B] None

[B]Technical Summary[/B]
[LIST]
[*][B]Independent Subculture (att_sub_cult_eastern_gupta):[/B] Twelve custom battle tiles (gupta_city_a/b, gupta_port_a/b across minor, small, and medium tiers) with red-sandstone masonry, central 24 m Nagara Shikhara inner sanctums, Vaishnava and Garuda granite statuary, and updated radar maps. All eleven vanilla Sassanid Custom Battle presets remain unaltered alongside six selectable Gupta presets.
[*][B]Campaign Settlement Conversion:[/B] Dedicated Nagara/Grama primary settlement chain with 3D Shikhara campaign models and native conquered-city conversion on both campaign and battle maps (including Ctesiphon), while Rome, Constantinople, and Ravenna retain their individual historical battle maps.
[*][B]Chaturanga and Nau-Bala Roster (21 Units):[/B] Fourteen land units (Forest Levy Spearmen, Deccan Highland Skirmishers, Gujarat Shield Bearers, Gupta Dhanurdhara, Sindhu Light Cavalry, Khandadhara, Nistrimsha Skirmishers, Ashvarohi, Kunta Heavy Spearmen, Royal Khadgadhara, Chhurika Infiltrators, Sikhardhara, Mahout and Indian War Elephants, Vira Champions) and seven Indian Ocean vessels, all with full-height unit cards and complete settlement garrisons.
[*][B]Religion, Trade, Offices, and Technologies:[/B] Custom Hinduism religion (att_rel_hinduism) with branching Tier-3 temples (Vishnu, Shiva, Vihara), four provincial edicts, seventy localized buildings, Harmosia monsoon trade route, four-member royal household, epigraphic court titles, and a forty-eight-node technology tree.
[*][B]Compatibility:[/B] Modifies startpos.esf, tile_map.tiles, and tile_upgrades.xml. Requires a new Grand Campaign; incompatible with other startpos or terrain-tile overhauls.
[/LIST]
```

---

## Creator Outreach Note (Email / Discord DM)

> **Subject:** Total War: Attila mod release: Gupta Empire (395 CE) custom subculture
>
> Hi [Creator Name],
>
> I just released v1.0 of a Gupta Empire (395 CE) overhaul for *Total War: Attila* and wanted to pass it along in case you ever cover historical Attila mods or siege battles.
>
> It runs on an independent subculture (`att_sub_cult_eastern_gupta`) rather than replacing the Sassanids, with twelve red-sandstone Nagara Shikhara battle cities and ports (six selectable in Custom Battle, including Pura and Harmosia), twenty-one land and naval units (bamboo longbowmen, war elephants, *khanda* infantry, Indian Ocean ships), a 48-tech Sanskrit tree, and a Grand Campaign starting in Makran with no DLC required.
>
> Workshop link: `https://steamcommunity.com/sharedfiles/filedetails/?id=3846996036`  
> Attached several DX11 campaign, elephant, and siege defense screenshots (`release/screenshots/01_` through `06_`). Thanks for your time either way.
>
> Best,  
> [Your Name]
