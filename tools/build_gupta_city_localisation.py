#!/usr/bin/env python3
"""
Builds 100% faction-scoped (faction = att_fact_makran) Gupta Empire city building names,
short descriptions, flavour texts, and a clean Hindu Dharma-Vijaya provincial edict icon.

Eliminates ALL Sassanid, Persian, Zoroastrian, Ahura Mazda, Shapur, Azadan, Pushtinghban,
Magi, King of Kings, Gondishapur, Persepolis, and statue references from Gupta city buildings
without touching Sassanid Persia or any other Eastern faction!

Outputs:
  - db/building_culture_variants_tables/gupta_city_building_variants.tsv
  - text/db/!gupta_city_buildings.loc.tsv
  - ui/skins/default/gupta_edict_dharma_vijaya.png (50x50 crisp golden-ivory edict emblem)
"""
import os, subprocess

ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"
VAN_BCV = os.path.join(ROOT, "vanilla_ref", "db", "building_culture_variants_tables", "building_culture_variants.tsv")
OUT_BCV = os.path.join(ROOT, "db", "building_culture_variants_tables", "gupta_city_building_variants.tsv")
OUT_LOC = os.path.join(ROOT, "text", "db", "!gupta_city_buildings.loc.tsv")

# Faction-scoped Gupta overrides for every Eastern / generic city building whose vanilla
# name, short description, or flavour text references Sassanids, Persia, Zoroastrianism,
# Ahura Mazda, Shapur, Azadan, Pushtinghban, Magi, King of Kings, or statues.
# Format: building_key -> (Name, Short Description, Flavour Text)
# Note: ZERO caste/varna/hereditary wording anywhere!
GUPTA_BUILDINGS = {
    # --- Major & Minor Settlements ---
    "att_bld_eastern_sassanid_city_major_1": (
        "Small Nagara",
        "The humble foundations of a Gupta provincial capital.",
        "Laid out in the classical Indian urban plan with broad market avenues, stepped wells, and red-sandstone ramparts, a rising Gupta nagara anchors imperial rule and caravan trade along the western frontier.",
    ),
    "att_bld_eastern_sassanid_city_major_2": (
        "Nagara",
        "A thriving hub of imperial governance and industrious endeavour.",
        "As merchants, artisans, and garrison families settle behind its sandstone walls, the city grows into a prosperous regional seat connected by coastal dhows and overland roads to Gujarat and the Ganges heartland.",
    ),
    "att_bld_eastern_sassanid_city_major_3": (
        "Large Nagara",
        "A radiant beacon of Gupta commerce, arts, and order.",
        "Pillared assembly halls, terracotta-roofed mansions, and bustling craft quarters proclaim the wealth of the Gupta Golden Age. Guilds regulate weights and coinage while imperial magistrates uphold the law.",
    ),
    "att_bld_eastern_sassanid_city_major_4": (
        "Imperial Mahanagara",
        "Grandeur and civic harmony worthy of Pataliputra itself.",
        "Modelled on the great capitals of Pataliputra and Ujjain, an Imperial Mahanagara unites grand gateways, shaded boulevards, waterworks, and stone-carved pavilions into a monument of Gupta civilization.",
    ),
    "att_bld_eastern_sassanid_city_minor_generic_1": (
        "Grama",
        "Small frontier communities thrive through shared endeavour.",
        "Clustered around a communal well and watchtower, a frontier grama shelters farmers, herders, and road-wardens guarding the approaches to the province.",
    ),
    "att_bld_eastern_sassanid_city_minor_generic_2": (
        "Village",
        "For most townsfolk, a sturdy village is their whole world.",
        "Brick storehouses, drying yards, and a local headman's courtyard turn a modest settlement into a dependable supplier of grain, wool, and recruits.",
    ),
    "att_bld_eastern_sassanid_city_minor_generic_3": (
        "Market Town",
        "Busy crossroads towns attract ambitious merchants and builders.",
        "Positioned along trade tracks and coastal coves, Gupta market towns host weekly fairs where overland caravans exchange horses, salt, and spices for Indian textiles and fine metalwork.",
    ),
    "att_bld_eastern_sassanid_city_minor_generic_4": (
        "Fortified Town",
        "Behind strong ramparts, prosperous towns form the backbone of an empire.",
        "Walled storehouses, stone civic halls, and well-drilled town garrisons make a fortified Gupta town both an economic anchor and a hard nut for raiders to crack.",
    ),

    # --- Civic Caravans ---
    "att_bld_eastern_sassanid_civic_caravans_2": (
        "Caravan Rest-House",
        "Shaded courtyards and fresh water welcome weary travellers.",
        "Across the highways linking the Indus, Gujarat, and the Arabian Sea, Gupta dharamshalas and sarais offered safe lodging, stables, and wells to travelling sarthavaha merchant trains.",
    ),
    "att_bld_eastern_sassanid_civic_caravans_3": (
        "Sarthavaha Lodge",
        "Long roads reward those who shelter both beasts and ledgers.",
        "Organized by seasoned caravan leaders known as sarthavahas, fortified trade lodges housed pack camels, bonded warehouses, and moneychangers handling gold dinaras across frontier borders.",
    ),
    "att_bld_eastern_sassanid_civic_caravans_4": (
        "Grand Caravanserai",
        "Silk, spices, ivory, and news from distant seas converge here.",
        "A walled emporium where maritime cargoes from Barygaza meet overland convoys bound for Central Asia and the Mediterranean. Guild agents inspect seals, levy customs, and broker distant ventures.",
    ),

    # --- Civic Court, Justice, Gardens, Entertainment, Palaces, Schools ---
    "att_bld_eastern_sassanid_civic_court_2": (
        "Sabhamandapa Courthouse",
        "By Dharma and royal charter, justice shall be heard openly.",
        "Under Gupta rule, provincial magistrates and learned jurists convened in pillared sabhamandapa courts to settle commercial disputes, register land grants on copper plates, and uphold royal decrees.",
    ),
    "att_bld_eastern_sassanid_civic_court_entertain_3": (
        "Chaugan Riding Ground",
        "Swift mounts and steady hands sharpen a rider's eye in peace.",
        "Equestrian contests, chariot races, and mounted ball games drew cheering crowds across Gupta cities while honing the horsemanship and teamwork of cavalry officers between campaigns.",
    ),
    "att_bld_eastern_sassanid_civic_court_entertain_4": (
        "Grand Arena",
        "Festivals of wrestling, archery, and horsemanship rally the city.",
        "From wrestling rings and archery displays to grand seasonal festivals, public arenas celebrated martial prowess and civic unity while keeping the populace in high spirits.",
    ),
    "att_bld_eastern_sassanid_civic_court_gardens_3": (
        "Lotus Gardens",
        "Cool pools and flowering groves calm the heat of the frontier.",
        "Indian urban planners prized shaded udyana pleasure gardens fed by stone channels and lotus tanks. Mango trees, jasmine pavilions, and cool colonnades offered relief from the dry coastal sun.",
    ),
    "att_bld_eastern_sassanid_civic_court_gardens_4": (
        "Imperial Udyana",
        "A serene sanctuary of lotus pools, pavilions, and fragrant shade.",
        "Inspired by the royal gardens of Ujjain and Pataliputra, an Imperial Udyana blends terraced water basins, carved sandstone balustrades, and shaded walkways into a showcase of refined Gupta court life.",
    ),
    "att_bld_eastern_sassanid_civic_court_palace_3": (
        "Rajabhavana Palace",
        "Dignity in stone proclaims the permanence of imperial rule.",
        "A governor's Rajabhavana brings together treasury vaults, audience halls, and diplomatic chambers beneath red-sandstone arches and carved timber balconies.",
    ),
    "att_bld_eastern_sassanid_civic_court_palace_4": (
        "Maharajadhiraja's Palace",
        "A grand court worthy of the Emperor's western viceroy.",
        "With columned durbar halls, gold-inlaid banners of the Garuda, and bustling chanceries, this palace projects the majesty of Emperor Chandragupta II Vikramaditya across the western frontier.",
    ),
    "att_bld_eastern_sassanid_civic_court_palace_5_legendary": (
        "Imperial Rajagriha",
        "The splendour of the Gupta Golden Age made manifest in stone.",
        "Rising above the skyline in terraced sandstone courts, gilded spires, and pillared audience halls, the Imperial Rajagriha stands as a western seat of Indian empire, law, and scholarship.",
    ),
    "att_bld_eastern_sassanid_civic_court_school_3": (
        "Pustakalaya Library",
        "Preserved wisdom illuminates both statecraft and the stars.",
        "Shelves of palm-leaf manuscripts and birch-bark scrolls preserve treatises on astronomy, medicine, grammar, and polity, copied by dedicated scribes under royal and guild endowments.",
    ),
    "att_bld_eastern_sassanid_civic_court_school_4": (
        "Imperial Vidyapeetha",
        "A renowned seat of astronomy, mathematics, and classical learning.",
        "Modelling itself on the celebrated colleges of Ujjain, Takshashila, and Pataliputra, a Gupta Vidyapeetha gathers mathematicians, physicians, poets, and jurists whose discoveries enrich the entire realm.",
    ),

    # --- Local Palaces ---
    "att_bld_eastern_sassanid_civic_localpalace_2": (
        "Adhikarana Estate",
        "Firm local administration keeps the frontier roads secure.",
        "Serving as both residence and tax office, the local administrator's estate maintains harvest ledgers, garrison rations, and copper-plate charters for surrounding villages.",
    ),
    "att_bld_eastern_sassanid_civic_localpalace_3": (
        "Kumaramatya's Hall",
        "An imperial officer answers directly to the throne for provincial order.",
        "Appointed by the crown as Kumaramatyas, Gupta provincial officials coordinated revenue collection, road upkeep, and local courts with remarkable administrative discipline.",
    ),
    "att_bld_eastern_sassanid_civic_localpalace_4": (
        "Governor's Rajabhavana",
        "Orderly governance turns frontier districts into loyal heartlands.",
        "From this fortified sandstone compound, the provincial governor oversees treasurers, guild delegates, and frontier commanders, uniting distant settlements under Gupta law.",
    ),

    # --- Civic Markets ---
    "att_bld_eastern_sassanid_civic_market_2": (
        "Shreni Bazaar",
        "Craft guilds and merchants bring every corner of the realm to market.",
        "In Gupta cities, urban commerce was driven by organized shreni guilds of weavers, metalworkers, potters, and bankers. Guilds minted credit notes, guaranteed fair weights, and funded civic works across the marketplace.",
    ),
    "att_bld_eastern_sassanid_civic_market_food_3": (
        "Grain & Provision Market",
        "Well-stocked granaries and stalls feed growing armies and towns.",
        "Bustling stalls of wheat, rice, pulses, dates, and dried fish sustain the urban population, while royal inspectors monitor measures and guard against famine.",
    ),
    "att_bld_eastern_sassanid_civic_market_food_4": (
        "Grand Provision Market",
        "Abundant harvests and swift transport keep the city prosperous.",
        "Covered arcades and vaulted storehouses gather regional produce and coastal catches alike, turning food trade into steady municipal wealth.",
    ),
    "att_bld_eastern_sassanid_civic_market_spice_3": (
        "Spice & Silk Exchange",
        "Black pepper, sandalwood, and fine cottons draw buyers from afar.",
        "Indian merchants commanded the maritime spice trade between Malabar, Gujarat, Arabia, and the Red Sea. In the exchange, brokers weighed pepper, cardamom, indigo, and fine muslins bound for distant ports.",
    ),
    "att_bld_eastern_sassanid_civic_market_spice_4": (
        "Grand Emporium",
        "He who commands the sea-lanes commands the wealth of nations.",
        "Gold dinaras, Roman solidi, and Aksumite coins change hands daily beneath the shaded colonnades of the Grand Emporium, where Indian luxury wares command top prices.",
    ),

    # --- Military Cavalry, Infantry & Minor ---
    "att_bld_eastern_sassanid_military_cavalry_1": (
        "Ashva Corral",
        "Swift mounts must be bred, broken, and schooled for war.",
        "Importing sturdy warhorses from Sindhu, Kamboja, and the western steppes, Gupta remount officers trained colts to tolerate trumpets, banners, and the roar of battle.",
    ),
    "att_bld_eastern_sassanid_military_cavalry_2": (
        "Ashvarohi Stables",
        "Disciplined horsemen strike fast and turn the tide of battle.",
        "Masonry stables and riding yards house light Sindhu scouts and rising squadrons of armoured Ashvarohi lancers, drilled in wheeling charges and lancework.",
    ),
    "att_bld_eastern_sassanid_military_cavalry_3": (
        "Ashvarohi Compound",
        "Lance, sword, and saddle: a rider must master every weapon.",
        "Expanded paddocks, tack workshops, and training rings forge elite cavalry troopers and their war-elephants' mounted escorts into a cohesive striking arm.",
    ),
    "att_bld_eastern_sassanid_military_cavalry_4": (
        "Royal Cavalry & Elephant Stables",
        "The thunder of the Chaturanga host breaks every enemy line.",
        "Grand royal stables and armoured elephant pilkhanas equip the crown's finest Ashvarohi cavalry and war elephants for decisive frontier campaigns.",
    ),
    "att_bld_eastern_sassanid_military_infantry_2": (
        "Padati Infantry Quarters",
        "Steadfast foot soldiers hold the ground where empires stand.",
        "Unlike realms that neglected their foot soldiers, the Gupta Chaturanga army prized disciplined infantry—bamboo longbowmen, shield-bearers, and khanda swordsmen drilled to hold firm in pitched battle.",
    ),
    "att_bld_eastern_sassanid_military_infantry_3": (
        "Padati Barracks",
        "Train hard with bow, shield, and khanda; discipline saves lives.",
        "Walled drill yards and armouries house professional Gupta foot regiments, rehearsing volley archery, shield walls, and counter-cavalry formations.",
    ),
    "att_bld_eastern_sassanid_military_infantry_4": (
        "Royal Khadgadhara Barracks",
        "Sworn to the Garuda banner, the royal guard yields no ground.",
        "Quartered in monumental sandstone barracks, veteran sword-guards and master archers train ceaselessly to anchor the centre of the imperial battle line.",
    ),
    "att_bld_eastern_sassanid_military_minor_1": (
        "Frontier Levy Camp",
        "Local volunteers muster here to learn spear and formation.",
        "Frontier commanders summon regional recruits and forest trackers to drill with bamboo bows, javelins, and long spears before joining the field armies.",
    ),
    "att_bld_eastern_sassanid_military_minor_2": (
        "Muster Centre",
        "Organizing a regional levy demands stores, drillmasters, and order.",
        "Standardized shield racks, archery butts, and supply magazines allow frontier towns to equip dependable garrisons and skirmishers on short notice.",
    ),
    "att_bld_eastern_sassanid_military_minor_3": (
        "Garrison Encampment",
        "Constant drill turns frontier militia into reliable soldiers.",
        "Permanent barracks and watch-posts ensure that garrison detachments stay sharp, ready to repel steppe raids or coastal incursions.",
    ),
    "att_bld_eastern_sassanid_military_minor_4": (
        "Frontier Fortress Compound",
        "Every fortified town guards the approaches to the realm.",
        "Reinforced battlements, magazines, and veteran drill instructors make this military compound a formidable bastion along the empire's outer march.",
    ),

    # --- Ports (Military & Trade) ---
    "att_bld_eastern_sassanid_port_military_2": (
        "Small Gupta Naval Wharf",
        "A sheltered quay from which patrol dhows guard the coast.",
        "Teak-hulled Indian patrol craft berth along timber piers, escorting merchant shipping and scouting pirate coves across the Arabian Sea.",
    ),
    "att_bld_eastern_sassanid_port_military_3": (
        "Gupta Naval Port",
        "A maritime empire needs sturdy shipyards to project power.",
        "Slipways, ropewalks, and marine barracks outfit the Nau-Bala fleet with fast archer dhows and heavy Gujarat boarding vessels.",
    ),
    "att_bld_eastern_sassanid_port_military_4": (
        "Grand Gupta Naval Dockyard",
        "Great teak war-vessels launch here to command the western seas.",
        "Fortified sea-moles, dry docks, and naval arsenals build and supply the proudest squadrons of the Gupta navy, from siege barges to flagship mandiras.",
    ),
    "att_bld_eastern_sassanid_port_trade_2": (
        "Small Gupta Trade Docks",
        "Without monsoon shipping, coastal realms cannot flourish.",
        "Timed to the reliable monsoon winds between Gujarat, Makran, Arabia, and East Africa, coastal dhows unload timber, cotton, and spices at busy stone jetties.",
    ),
    "att_bld_eastern_sassanid_port_trade_3": (
        "Gupta Trading Port",
        "Wealth and rare wares flow daily across these quays.",
        "Customs houses, guild warehouses, and deep-water anchorages turn the harbour into a vital link along the Indian Ocean trade network.",
    ),
    "att_bld_eastern_sassanid_port_trade_4": (
        "Grand Gupta Emporium Port",
        "Merchant fleets from India, Aksum, and the Red Sea anchor here.",
        "Modelled on the legendary port of Barygaza, this grand harbour handles ocean-going merchantmen laden with ivory, silk, pearls, incense, and stamped gold coinage.",
    ),
    "att_bld_all_resources_port_trade_2": (
        "Gupta Trade Jetties",
        "Without monsoon shipping, coastal realms cannot flourish.",
        "Timed to the monsoon winds linking Gujarat, Makran, and the Red Sea, sturdy merchant dhows unload textiles, grain, and spices along stone jetties.",
    ),
    "att_bld_all_resources_port_trade_3": (
        "Gupta Trade Wharf",
        "Wealth and rare wares are weighed, taxed, and traded here.",
        "Customs officers and Indian merchant shrenis oversee bustling wharves where overland caravan goods transfer smoothly onto ocean-going ships.",
    ),
    "att_bld_all_resources_port_trade_4": (
        "Gupta Trade Port",
        "Ships from across the Indian Ocean dock here to trade.",
        "Broad quays, stone lighthouses, and bonded guild warehouses make this trading port a magnet for Aksumite, Arabian, and Mediterranean merchants alike.",
    ),

    # --- Waterworks & Stepwell Baths ---
    "att_bld_eastern_sassanid_water_baths_2": (
        "Public Bathhouse",
        "Clean water restores health and refreshes the bustling city.",
        "Indian cities placed great value on daily bathing and clean water. Stone-lined tanks, shaded changing rooms, and terracotta drains keep neighbourhoods clean and curb disease.",
    ),
    "att_bld_eastern_sassanid_water_baths_3": (
        "Stepwell Bathhouse",
        "Descend the cool stone steps and let the water renew you.",
        "Inspired by the carved vapi stepwells of western India, multi-tiered sandstone stairways descend to cool subterranean pools that serve both as clean reservoirs and social gathering places.",
    ),
    "att_bld_eastern_sassanid_water_baths_4": (
        "Royal Stepwell Baths",
        "Masterwork stone tanks bring cool serenity to an arid land.",
        "Adorned with pillared pavilions, subterranean cooling galleries, and filtered water channels, these grand royal stepwell baths keep the entire city healthy and refreshed.",
    ),
    "att_bld_eastern_sassanid_water_minor_3": (
        "Subterranean Water Channels",
        "Covered stone conduits carry sweet water securely over long distances.",
        "Engineered to defeat desert evaporation, covered masonry channels and cisterns tap foothill springs and deliver dependable water to farms and city tanks.",
    ),
    "att_bld_eastern_sassanid_water_storage_3": (
        "Cool Cistern Hall",
        "Vaulted stone chambers chill the air with flowing water.",
        "Deep underground cisterns paired with shaded air-shafts preserve cool drinking water through the fiercest summer months.",
    ),
    "att_bld_eastern_sassanid_water_storage_4": (
        "Grand Reservoir Vault",
        "Stored cold water is priceless in the scorching dry season.",
        "Thick plastered vaults and deep insulated reservoirs safeguard clean water and cool provisions for both townsfolk and campaigning armies.",
    ),

    # --- Generic Eastern Industry, Armoury, Orchards & Stonecraft ---
    "att_bld_all_agriculture_generic_1": (
        "Irrigated Fields",
        "With careful irrigation, frontier valleys yield rich harvests.",
        "Using check-dams, wells, and bunded earthen channels long perfected in western India, Gupta cultivators turn dry alluvial plains into productive fields of wheat, barley, and cotton.",
    ),
    "att_bld_all_industry_major_generic_1": (
        "Craft Workshops",
        "The industrious, beating heart of every Gupta city.",
        "From copper-smiths and ivory carvers to dyers of indigo and madder red, urban craft guilds power the manufacturing wealth of the Gupta Golden Age.",
    ),
    "att_bld_all_industry_major_mosaic_2": (
        "Terracotta & Tile Maker",
        "Fine architecture calls for kiln-fired brick and glazed tile.",
        "Gupta artisans excelled in moulded terracotta plaques, decorative brickwork, and warm ochre tiles used to adorn temple walls, civic arches, and merchant mansions.",
    ),
    "att_bld_all_industry_major_mosaic_3": (
        "Inlay & Plaster Workshop",
        "Beauty in stone and colour reflects the order of the realm.",
        "Skilled decorative craftsmen inlay coloured stone, shell, and polished lime plaster across courtyard floors, audience halls, and guild houses.",
    ),
    "att_bld_all_industry_major_mosaic_4": (
        "Master Decorative Guild",
        "One artisan creates beauty; an entire guild enriches the empire.",
        "Celebrated for delicate stone latticework, painted murals, and terracotta friezes, master guilds attract commissions from wealthy patrons across the western seas.",
    ),
    "att_bld_all_military_upgrades_armor_2": (
        "Armourer",
        "Quilted cotton, scale, and mail turn aside blade and arrow.",
        "Indian armourers combined tough layered textiles, riveted iron mail, and overlapping steel scales suited to fighting in both scorching deserts and humid coastal plains.",
    ),
    "att_bld_all_military_upgrades_armor_3": (
        "Wootz Armoury",
        "Clad a soldier in Indian steel and he may defend an empire.",
        "Renowned across the ancient world for crucible-forged wootz steel, Gupta armouries produce tempered khanda blades, domed helmets, and finely linked mail coats.",
    ),
    "att_bld_all_military_upgrades_armor_4": (
        "Royal Wootz Armoury",
        "Masterwork steel fit for imperial guards and royal champions.",
        "Royal foundries turn out mirror-bright steel cuirasses, armoured horse barding, and elephant head-plates that rival any forge from Rome to China.",
    ),
    "att_bld_all_resources_marble_mason_2": (
        "Pillar Carver",
        "Fluted stone pillars support the halls of dharma and kingship.",
        "Drawing on centuries of Indian stoneworking from Mathura and Sarnath, masons hew soaring monolithic pillars and lotus capitals for temples and civic halls.",
    ),
    "att_bld_all_resources_marble_mason_3": (
        "Temple Sculptor's Yard",
        "Carved sandstone brings classical beauty and permanence to the city.",
        "Master sculptors fashion intricate floral friezes, carved lintels, and Garuda pillar capitals in warm sandstone and marble for royal monuments and mandirs.",
    ),
    "att_bld_all_resources_marble_mason_4": (
        "Grand Stoneworks",
        "Enduring monuments hewn in sandstone, granite, and marble.",
        "Organizing quarrymen, architects, and master carvers, the Grand Stoneworks supplies dressed masonry for imperial palaces, stepwells, and soaring shikhara spires.",
    ),
    "att_bld_all_resources_orchards_1": (
        "Orchards",
        "Dates, pomegranates, and mangoes sustain a thriving province.",
        "Irrigated oasis groves and coastal orchards supply sweet fruit, shade, and marketable produce along the trade routes of Makran and western India.",
    ),
    "att_bld_all_resources_orchards_fruit_2": (
        "Fruit Orchard",
        "Figs, dates, and citrus yield a dependable seasonal harvest.",
        "Well-tended groves nourished by stone irrigation channels provide fresh fruit for town markets and passing merchant crews.",
    ),
    "att_bld_all_resources_orchards_fruit_3": (
        "Grand Fruit Plantation",
        "Bountiful groves enrich merchants and provision expedition fleets.",
        "Extensive irrigated plantations harvest crates of pomegranates, dates, and mangoes prized in both inland bazaars and overseas ports.",
    ),
    "att_bld_all_resources_orchards_fruit_4": (
        "Royal Fruit Dryery",
        "Preserved fruit feeds armies on campaign and ships at sea.",
        "Sun-dried dates, figs, and spiced preserves travel effortlessly along overland caravans and long monsoon sea voyages, turning local harvests into gold.",
    ),
}


def build_edict_icon():
    """Creates a crisp 50x50 Hindu Dharma-Vijaya edict icon matching vanilla att_edict_*.png style,
    replacing att_edict_zoroastrian_pursuit_truth (Zoroastrian fire-altar/Ahura Mazda icon)."""
    src_ico = os.path.join(ROOT, "ui", "skins", "default", "icon_religion_hinduism.png")
    dst_ico = os.path.join(ROOT, "ui", "skins", "default", "gupta_edict_dharma_vijaya.png")
    ps = (
        "Add-Type -AssemblyName System.Drawing\n"
        f"$src = New-Object System.Drawing.Bitmap('{src_ico}')\n"
        "$bmp = New-Object System.Drawing.Bitmap(50, 50, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)\n"
        "$g = [System.Drawing.Graphics]::FromImage($bmp)\n"
        "$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias\n"
        "$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic\n"
        "$g.Clear([System.Drawing.Color]::Transparent)\n"
        "# Warm golden-ivory ceremonial outer ring + rays matching vanilla 50x50 edict badge silhouette\n"
        "$penOuter = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(235, 245, 224, 178), 2.2)\n"
        "$penInner = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(190, 225, 165, 85), 1.4)\n"
        "$bgBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(195, 72, 28, 12))\n"
        "$g.FillEllipse($bgBrush, 5, 5, 40, 40)\n"
        "$g.DrawEllipse($penOuter, 5, 5, 40, 40)\n"
        "$g.DrawEllipse($penInner, 8, 8, 34, 34)\n"
        "$g.DrawImage($src, 11, 11, 28, 28)\n"
        "$penOuter.Dispose(); $penInner.Dispose(); $bgBrush.Dispose(); $g.Dispose(); $src.Dispose()\n"
        f"$bmp.Save('{dst_ico}', [System.Drawing.Imaging.ImageFormat]::Png)\n"
        "$bmp.Dispose()\n"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    print(f"[ICON] Generated {os.path.relpath(dst_ico, ROOT)} (50x50 Hindu Dharma-Vijaya edict emblem)")


def main():
    lines = open(VAN_BCV, encoding="utf-8-sig").read().splitlines()
    hdr = lines[0].split("\t")
    meta = "#building_culture_variants_tables;3;db/building_culture_variants_tables/gupta_city_building_variants" + "\t" * (len(hdr) - 1)

    # Index vanilla base Eastern rows (culture=att_cult_eastern, subculture='', faction='')
    base_rows = {}
    for ln in lines[2:]:
        if not ln.strip():
            continue
        cols = ln.split("\t")
        while len(cols) < len(hdr):
            cols.append("")
        d = dict(zip(hdr, cols))
        if d["culture"] == "att_cult_eastern" and d["subculture"] == "" and d["faction"] == "":
            base_rows[d["building"]] = cols

    out_bcv = [lines[0], meta]
    out_loc = [
        "key\ttext\ttooltip",
        "#Loc;1;text/db/!gupta_city_buildings.loc\t\t",
    ]

    idx_building = hdr.index("building")
    idx_culture = hdr.index("culture")
    idx_subculture = hdr.index("subculture")
    idx_faction = hdr.index("faction")
    idx_short = hdr.index("short_description")
    idx_flavour = hdr.index("flavour")

    count = 0
    for bkey, (name, short_desc, flavour) in GUPTA_BUILDINGS.items():
        if bkey not in base_rows:
            raise KeyError(f"Missing vanilla base att_cult_eastern row for {bkey}!")
        row = list(base_rows[bkey])
        short_key = f"gupta_cb_{bkey}"
        flav_key = f"gupta_cb_{bkey}"
        row[idx_culture] = "att_cult_eastern"
        row[idx_subculture] = ""
        row[idx_faction] = "att_fact_makran"
        row[idx_short] = short_key
        row[idx_flavour] = flav_key
        out_bcv.append("\t".join(row))

        loc_name_key = f"building_culture_variants_name_{bkey}att_cult_easternatt_fact_makran"
        out_loc.append(f"{loc_name_key}\t{name}\ttrue")
        out_loc.append(f"building_short_description_texts_short_description_{short_key}\t{short_desc}\ttrue")
        out_loc.append(f"building_flavour_texts_flavour_{flav_key}\t{flavour}\ttrue")
        count += 1

    os.makedirs(os.path.dirname(OUT_BCV), exist_ok=True)
    open(OUT_BCV, "w", encoding="utf-8", newline="\n").write("\n".join(out_bcv) + "\n")
    print(f"[GEN ] db\\building_culture_variants_tables\\gupta_city_building_variants.tsv ({count} faction-scoped Gupta rows)")

    os.makedirs(os.path.dirname(OUT_LOC), exist_ok=True)
    open(OUT_LOC, "w", encoding="utf-8", newline="\n").write("\n".join(out_loc) + "\n")
    print(f"[LOC ] text\\db\\!gupta_city_buildings.loc.tsv ({len(out_loc) - 2} entries)")

    build_edict_icon()


if __name__ == "__main__":
    main()
