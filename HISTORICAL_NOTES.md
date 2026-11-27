# Gupta Empire (395 CE): Historical Sources, Epigraphy, and Design Notes

**Modification:** *Gupta Empire (395 CE): Western Frontier Expedition* (*Total War: Attila*)  
**Subculture Key:** `att_sub_cult_eastern_gupta`  
**Campaign Start:** 395 CE, Gedrosia / Makran (`Pura`, `Harmosia`, `Phra`)

---

## I. Chronology and Geographical Premise (395 CE)

The start date of *Total War: Attila* (395 CE) falls in the middle of the reign of Maharajadhiraja Chandragupta II Vikramaditya (r. c. 375-415 CE), son of Samudragupta. Between approximately 388 and 409 CE, the imperial Gupta court conducted sustained military operations in western India against the Western Kshatrapas, the Saka dynasty governing Malwa, Gujarat, and Saurashtra. This conquest is fixed chronologically by the Udayagiri cave inscription dated to Gupta Era 82 (401/402 CE), the cessation of Western Kshatrapa silver coinage under Rudrasimha III, and the subsequent issue of Gupta silver drachmas modeled directly on Kshatrapa fabric (Altekar 1957). Annexation of Gujarat brought the port of Bharukachchha (Barygaza) into the imperial fisc, connecting the Gupta realm directly to monsoon shipping networks across the Arabian Sea toward Hormuz (Harmosia), southern Arabia (Himyar), Aksum, and Roman Egypt (Tomber 2008).

### Treatment of the Base Campaign Map Boundary
The vanilla Grand Campaign map terminates along the eastern edge of Gedrosia (Makran: Pura, Phra, and Harmosia), immediately west of the lower Indus (*Sindhu*) valley. Rather than substituting Pura for Pataliputra or Ujjain, the campaign represents a western frontier military command (*Pashchima Skandhavara*) established in Makran during Chandragupta II's western campaigns. Two historical officers attested in Chandragupta II's own western inscriptions hold starting command and ministerial roles:

- **Mahasenapati Amrakardava:** Recorded in the Sanchi stone inscription of Gupta Era 93 (412/413 CE) as an officer in Chandragupta II's service who *"obtained banners of victory in many battles"* and endowed the Buddhist establishment at Kakanadabota (Sanchi) (Fleet 1888, no. 5).
- **Virasena (*Sandhivigrahika*):** Chandragupta II's hereditary minister of war and peace from Pataliputra, whose Udayagiri cave inscription records that he accompanied the emperor westward *"with the desire to conquer the whole earth"* and dedicated a rock-cut shrine to Shiva (Fleet 1888, no. 6).

Supply and mercantile revenue from Gujarat are represented by the Harmosia monsoon trade route, which generates maritime trade tariffs and import commodities through Harmosia's harbor and halts if the port is blockaded or captured. Geopolitically, the expedition faces Sassanid Persia to the west and Kidarite Hunnic groups descending from Bactria into Khwarasan, while maintaining maritime trade relations with Aksum, Himyar, and the Eastern Roman Empire.

---

## II. Primary Epigraphic, Numismatic, Literary, and Material Sources

The institutional, architectural, and military design draws on the following fourth- to sixth-century sources:

| Category | Source | Date | Application in Modification |
| :--- | :--- | :--- | :--- |
| Epigraphy | Allahabad Pillar Inscription (*Prayaga Prashasti*) of Samudragupta, composed by Harishena | c. 350-375 CE | *Digvijaya*, *Samanta* feudatory system, *Kumaramatya*, *Mahadandanayaka*, *Sandhivigrahika*, *Dharma-Vijaya* |
| Epigraphy | Udayagiri Cave Inscription of Virasena | c. 401 CE | Minister Virasena, western expedition framing, Shaiva and Vaishnava patronage |
| Epigraphy | Sanchi Stone Inscription of Amrakardava | 412/413 CE | Starting field commander Mahasenapati Amrakardava, religious endowments |
| Epigraphy and Metallurgy | Mehrauli Iron Pillar of King Chandra | c. 400 CE | *Iron Pillar Metallurgy* technology, *Garudadhvaja* (Garuda-crested Vaishnava standard) |
| Epigraphy | Damodarpur Copper-Plate Inscriptions | 444-543 CE | *Bhukti* and *Vishaya* provincial structure, *Nagarashreshthi*, *Sarthavaha*, *Tamrapatra* charters, *Adhikarana* councils |
| Epigraphy | Junagadh Rock Inscription of Skandagupta (Governors Parnadatta and Chakrapalita) | 455-458 CE | *Grand Embankment Reservoirs* (*Sudarshana*), *Vapi* stepwells, governor naming pool |
| Numismatics | Gupta Gold *Suvarna Dinaras* (Archer, Horseman, Lion-Slayer, and *Garudadhvaja* types) | 375-455 CE | *Suvarna Dinara* coinage technology, bamboo longbow and straight *khanda* sword typology, clean-shaven royal portraiture |
| Travelogue | Faxian, *Foguoji* (*A Record of Buddhistic Kingdoms*) | 399-412 CE | Light *Bhaga* agrarian taxation, charitable rest houses (*dharamshalas*), coexistence of Vaishnava/Shaiva shrines and *Vihara* colleges |
| Archaeology and Art | Dashavatara Temple (Deogarh), Bhitargaon Brick Temple, Ajanta Caves 1, 2, and 17 | c. 400-520 CE | Red-sandstone and brick *Nagara Shikhara* battle citadels, Vaishnava statuary, *kanchuka* tunics, curved bucklers, *khanda* swords, sea-vessel iconography |
| Treatises and Literature | Kautilya (*Arthashastra*), Kamandaka (*Nitisara*), *Dhanurveda*, *Gajashastra*, *Surya Siddhanta*, Kalidasa (*Raghuvamsha*) | 3rd c. BCE - 5th c. CE | *Chaturanga* organization, *Vyuha* battle arrays, *Nistrimsha* and *Chhurika* blades, *Sikhardhara* incendiary pots (*Arthashastra* 13.4), *Guptachara* agents, *Navadhyaksha* admiralty |

---

## III. Subculture Architecture, Settlement Conversion, and Religion

### Independent Subculture (`att_sub_cult_eastern_gupta`)
Rather than modifying the base Sassanid asset pool globally, Gupta settlement architecture is isolated under `att_sub_cult_eastern_gupta` using twelve custom battle tiles (`gupta_city_a`, `gupta_city_b`, `gupta_port_a`, and `gupta_port_b` across minor, small, and medium tiers), updated tactical radar maps, and dedicated routing in `tile_upgrades.xml` and `tile_map.tiles`.

Wall, gatehouse, bastion, and domestic textures use red sandstone and ochre terracotta palettes derived from early Classical north and west Indian masonry and brick construction (Meister, Dhaky, and Deva 1988). Fortified cities center on an elevated 24 m *Nagara Shikhara* temple sanctum flanked by defensive arrow towers, while Zoroastrian fire monuments and winged reliefs are replaced with clean-shaven Vaishnava and Garuda granite statuary reflecting Chandragupta II's title *Paramabhagavata* (Willis 2009).

On the campaign map, the faction uses a dedicated primary settlement chain (*Small Nagara* through *Imperial Mahanagara* for major cities; *Grama* through *Fortified Town* for minor towns) whose 3D city models incorporate scaled *Nagara Shikhara* spires and saffron *dhvaja* banners. Conquering any foreign settlement offers native conversion into the Gupta chain, updating both campaign-map architecture and battle tiles (including Ctesiphon). Consistent with vanilla *Total War: Attila*, Rome, Constantinople, and Ravenna retain their individual historical battle maps when captured while converting normally on the campaign map.

### Hinduism (`att_rel_hinduism`) and Civic Localization
The state religion employs a custom Om-Lotus symbol, four provincial edicts (*Dharma-Vijaya*, *Shreni Guild Charter*, *Chaturanga Muster*, and *Vidyapeetha Patronage*), and exclusive major and minor temple chains that provide Pushkarini tank growth alongside religious and civic bonuses. Provincial capital shrines branch at Tier 3 into the **Temple of Vishnu** (maritime trade and *Shreni* guild commerce), the **Temple of Shiva** (*vapi* stepwell sanitation, armour forging, and infantry training), and the **Hindu Vihara** (monastic *Vidyapeetha* scholarship and research rate). All seventy provincial civic, judicial, military, hydraulic, and port buildings are localized in Classical Sanskrit and English terminology (*Sabhamandapa*, *Sarthavaha Lodge*, *Imperial Udyana*, *Pustakalaya*, *Imperial Vidyapeetha*, *Gajashala*, *Wootz Armoury*, and *Vapi Stepwell Baths*).

---

## IV. Military Organization: *Chaturanga* and *Nau-Bala* (21 Units)

Classical Indian military manuals classify armed forces into four operational arms (*Chaturanga*: *Padati* infantry, *Ashva* cavalry, *Gaja* war elephants, and archery/command) and six recruitment categories (*maula* hereditary royal troops, *bhrita* paid regulars, *shreni* guild levies, *mitra* allied contingents, *amitra* enemy defectors, and *atavika* forest tribes). Along the western coast, maritime operations were administered under the *Navadhyaksha* (Superintendent of Shipping).

### Land Roster (14 Units)

| Unit | Tier | Role | Historical Basis and Caveats |
| :--- | :--- | :--- | :--- |
| **Forest Levy Spearmen** | T1 | Light Levy Spear | *Atavika-bala* forest and rural levies enumerated in *Arthashastra* 9.2 and Kamandaka's *Nitisara*. |
| **Deccan Highland Skirmishers** | T1 | Light Javelinmen | Vindhya and Deccan hill skirmishers equipped with weighted *tomara* javelins and hide bucklers. |
| **Gujarat Shield Bearers** | T1-T2 | Medium Line Spearmen | Regular infantry raised from western Indian urban centers following the Kshatrapa conquest, wearing *loha-jalika* mail over *kanchuka* tunics. |
| **Gupta Dhanurdhara** | T1-T2 | Heavy Bamboo Longbowmen | Six-foot Indian bamboo longbows (*dhanus*) firing iron-headed cane shafts, attested from Arrian through Chandragupta II's Archer gold *dinaras*. |
| **Sindhu Light Cavalry** | T1-T2 | Light Scout Cavalry | Horsemen mounted on *Sindhu* and *Kamboja* breeds praised in the *Mahabharata* and *Arthashastra* 2.30. |
| **Khandadhara** | T2 | Light Ambush Swordsmen | Infantry carrying straight, broad-tipped *khanda* swords and compact hide bucklers depicted in Ajanta Cave 17 murals. |
| **Nistrimsha Skirmishers** | T2 | Light Flank Swordsmen | Named for the curved *nistrimsha* cutting sword listed in *Arthashastra* 2.18 and carved on early Classical reliefs. |
| **Ashvarohi** | T2-T3 | Heavy Shock Cavalry | Aristocratic lancers combining Saka-Kushan lamellar horse barding with Gupta cavalry armament shown on Chandragupta II's Horseman coinage. |
| **Kunta Heavy Spearmen** | T3-T4 | Heavy Spear Infantry | Named for the long iron-shod *kunta* war-spear of *Dhanurveda* manuals; upgrades from Gujarat Shield Bearers via *Skandhavara Fortress Camps*. |
| **Royal Khadgadhara** | T3-T4 | Heavy Guard Swordsmen | Hereditary *maula* household troops wearing gilded scale and mail cuirasses with heavy crucible-steel *khanda* blades. |
| **Chhurika Infiltrators** | T3 | Covert Armour-Piercers | Modeled on the *Tikshna* covert fighters of *Arthashastra* and *Nitisara*, armed with crucible-steel *chhurika* combat daggers. |
| **Sikhardhara** | T3 | Incendiary Siege Infantry | Derived from the incendiary clay-pot recipes (*agni-yantra*, resin, oil, and combustibles) detailed for siege operations in *Arthashastra* Book 13. |
| **Mahout and Indian War Elephants** | T3 | Armoured War Elephants | Trained in royal *gajashalas* according to *Gajashastra* practice, guided by *ankushadhara* mahouts with archers in armoured howdahs. |
| **Vira Champions** | T4 | Elite Court Duelists | Aristocratic champions (*Vira* in Kalidasa's *Raghuvamsha*) prioritizing quilted silk-and-leather mobility and mastery of the *khanda*. |

### *Nau-Bala* Naval Roster (7 Vessels)
Vessel classifications follow the distinction between coastal *Samanya* craft and ocean-going *Vishesha* vessels in Indian maritime treatises and Ajanta Cave 2 ship paintings: **Coastal Levy Dhow** (stitched-plank patrol craft), **Dhanurdhara War-Dhow** (lateen-rigged longbow vessel), **Saurashtra Raider** (fast teak ramming interceptor carrying *Khandadhara* marines), **Gujarat Heavy Boarding Galley** (ocean-going guild marine warship, admiral-eligible), **Sikhardhara Fire-Ship** (incendiary pot assault craft), **Barygaza Siege-Barge** (floating *yantra* artillery platform), and **Royal Mandira Flagship** (*Navadhyaksha* command vessel with twin bolt-throwers and *Royal Khadgadhara* archer-marines, admiral-eligible).

---

## V. Administration, Court Hierarchy, and Technology Tree

### Epigraphic Offices and Agents
Ministerial positions reflect administrative titles attested across Gupta inscriptions: *Maharajadhiraja* (Emperor), *Kumaramatya* (Royal Minister), *Bhandagaradhikrita* (Chief Treasurer), *Mahabaladhikrita* (High Military Commander), *Mahashvapati* (Master of Horse), *Mahadandanayaka* (Chief Magistrate and General), and *Mahasenapati* (Supreme Field Commander). Internal politics are divided between the **Imperial House of Gupta** and the **Council of Samantas**, while campaign agents are localized as *Acharya* (priest), *Guptachara* (spy), and *Yoddha Champion* (champion).

### 48-Node Technology Tree
- **Dharma and Statecraft (24 Civic Technologies):** *Barygaza Maritime Customs*, *Krishi-Shastra Agronomy*, *Tamrapatra Copper Charters*, *Classical Jurisprudence and Codes*, *Vidyapeetha Patronage*, *Dharma-Vijaya Concord*, *Dakshina Monsoon Trade Guilds*, *Surya Siddhanta and Golden Learning*, *Bhukti and Vishaya Provinces*, *Digvijaya Imperial Mandate*, *Imperial Foundry Workshops*, *Bhaga Land Survey*, *Crucible Steel and Textile Shrenis*, *Shreni Guild Apprenticeships*, *Vapi Stepwells and Canals*, *Nagarashreshthi City Councils*, *Kumaramatya Administration*, *Grand Embankment Reservoirs*, *Grand Agrahara Endowments*, *Suvarna Dinara Gold Coinage*, *Nagara Temple Architecture*, *Akshapatala Revenue Ledgers*, *Shreni Caravan Charters*, and *Arthashastra Statecraft*.
- **Chaturanga Warfare (24 Military Technologies):** *Dhanurveda Master Archery*, *Vyuha Battle Formations*, *Sindh and Kamboja Warhorse Studs*, *Combined Chaturanga Tactics*, *Khanda and Mail Armouries*, *Frontier Levy Muster*, *Yantra Siege Engineering*, *Iron Pillar Metallurgy*, *Ashva-Shastra Horsemanship*, *Samanta Feudatory Contingents*, *Shastra-Vidya Martial Schools*, *Vikramaditya's Royal Guard*, *Skandhavara Fortress Camps*, *Imperial Arsenals and Shipyards*, *Mahasenapati Muster Reviews*, *Ashvarohi Shock Cavalry*, *Tempered Steel Helmets and Mail*, *Standardised Dinara Pay*, *Chaturanga Four-Fold Doctrine*, *Guptachara Intelligence Network*, *Bhandagara Supply Trains*, *Grand Dhanurveda Samhita*, *Imperial Martial Academies*, and *Gaja-Shastra War Elephants*.

---

## VI. Engine Constraints and Methodological Caveats

Where *Total War: Attila*'s engine architecture imposes hard limits, the design makes three explicit compromises. First, because the vanilla campaign map ends at Gedrosia, Makran serves as a western expeditionary theatre rather than the Gangetic heartland; the unplayable eastern parchment margin is annotated as the *Gupta Heartland* and *Barygaza* to clarify the geographic link. Second, because Attila's siege pathfinding, ladder placement, and siege-tower docking rely on precompiled navmesh footprints in `tile_map.tiles`, the twelve Gupta battle tiles preserve navigable base wall layouts while replacing architecture, red-sandstone textures, central *Nagara Shikhara* temple sanctums, statuary, and tactical radar maps natively within `att_sub_cult_eastern_gupta`. Third, unit and character voiceovers inherit Attila's Eastern voice pool (`att_sub_cult_eastern_desert`), as proprietary Wwise soundbank compilation prevents replacing Sanskrit battle dialogue without corrupting vanilla audio archives.

**Methodological note:** This modification represents fourth-century Gupta military, architectural, and commercial institutions strictly for historical strategy gameplay; depiction of late antique empires does not endorse the social hierarchies or inequalities of the period.

---

## VII. Select Bibliography

- Altekar, A. S. (1957). *The Coinage of the Gupta Empire*. Varanasi: Numismatic Society of India.
- Bakker, H. (2014). *The World of the Skandapurana: Northern India in the Sixth and Seventh Centuries*. Leiden: Brill.
- Fleet, J. F. (1888). *Corpus Inscriptionum Indicarum, Vol. III: Inscriptions of the Early Gupta Kings and Their Successors* (rev. D. R. Bhandarkar, B. Ch. Chhabra, and G. S. Gai, Archaeological Survey of India, 1981).
- Kangle, R. P. (1960-1965). *The Kautiliya Arthasastra*, 3 vols. University of Bombay.
- Legge, J. (trans., 1886). *A Record of Buddhistic Kingdoms: Being an Account by the Chinese Monk Fa-Hien of His Travels in India and Ceylon (A.D. 399-414)*. Oxford: Clarendon Press.
- Meister, M. W., Dhaky, M. A., and Deva, K. (1988). *Encyclopaedia of Indian Temple Architecture, Vol. II, Part 1: North India, Foundations of North Indian Style c. 250 B.C.-A.D. 1100*. Princeton University Press.
- Olivelle, P. (2013). *King, Governance, and Law in Ancient India: Kautilya's Arthasastra*. Oxford University Press.
- Tomber, R. (2008). *Indo-Roman Trade: From Pots to Pepper*. London: Duckworth.
- Willis, M. (2009). *The Archaeology of Hindu Ritual: Temples and the Establishment of the Gods*. Cambridge University Press.
