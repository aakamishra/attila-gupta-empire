#!/usr/bin/env python3
"""
Generates Total War: Attila Campaign Intro Flyover Narrator DB & LOC files
for the Gupta Empire (att_fact_makran):
  - db/advice_threads_tables/gupta_advice_threads.tsv
  - db/advice_levels_tables/gupta_advice_levels.tsv
  - text/db/!gupta_advice.loc.tsv
"""
import os

ROOT = r"C:\Users\aakam\Documents\mods\AttilaMods\attila\gupta_mod"

BEATS = [
    (
        "2139675001",
        "gupta_advice_intro_flyby_1",
        "The Gupta Empire",
        "From the golden court of Pataliputra, Emperor Chandragupta II Vikramaditya has dispatched Mahasenapati Amrakardava and Minister Virasena westward. Across the frontier province of Makran, from Pura to Harmosia and Phra, the Garuda banner now rises.",
    ),
    (
        "2139675002",
        "gupta_advice_intro_flyby_2",
        "The Gupta Empire",
        "To the west towers the mighty Sassanid Empire. Makran has cast off Persian hegemony to stand as a sovereign Gupta march—yet the Shahanshah's armies at Ctesiphon watch our border with cold suspicion, even as war with Rome looms on their far frontier.",
    ),
    (
        "2139675003",
        "gupta_advice_intro_flyby_3",
        "The Gupta Empire",
        "Beyond the northern passes ride the Kidarite White Huns, fierce horse-lords raiding the caravan trails between Bactria and Persia. Hold the mountain gates of Phra and break their vanguard before they strike the heart of your realm.",
    ),
    (
        "2139675004",
        "gupta_advice_intro_flyby_4",
        "The Gupta Empire",
        "To the south, the monsoon winds carry wealth from Barygaza and the Indian heartland to Harmosia's harbour. Treaties with Aksum, Himyar, and Constantinople fill your coffers—guard these sea lanes and sustain the Imperial Trade Route from Pura.",
    ),
    (
        "2139675005",
        "gupta_advice_intro_flyby_5",
        "The Gupta Empire",
        "Raise sacred Hindu mandirs, advance the scholarship of Nalanda, and marshal the four-fold Chaturanga host—Dhanurdhara longbowmen, armoured Ashvarohi cavalry, and war elephants. Go forth, Mahasenapati, and carry the Golden Age of the Guptas westward!",
    ),
]


def write_tsv(rel_path, lines):
    out_path = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[WROTE] {rel_path} ({len(lines) - 2} rows)")


def main():
    # 1. db/advice_threads_tables/gupta_advice_threads.tsv (version 0)
    thread_lines = [
        "thread",
        "#advice_threads_tables;0;db/advice_threads_tables/gupta_advice_threads",
    ]
    for _, thread_key, _, _ in BEATS:
        thread_lines.append(thread_key)
    write_tsv(r"db\advice_threads_tables\gupta_advice_threads.tsv", thread_lines)

    # 2. db/advice_levels_tables/gupta_advice_levels.tsv (version 3)
    level_lines = [
        "\t".join([
            "key",
            "advice_thread",
            "advice_thread_level",
            "points_needed",
            "game_area",
            "category",
            "sub_category",
            "max_repeat_count",
            "repeat_interval",
            "pause_battle",
            "priority_level",
            "high_verbosity_only",
            "locatable",
            "parameter",
            "on_display_script",
            "on_click_script",
            "suppressible",
            "uninhibitable",
            "audio_clip",
            "advisor_name",
            "for_loading_screen",
            "movie_link",
        ]),
        "#advice_levels_tables;3;db/advice_levels_tables/gupta_advice_levels" + ("\t" * 21),
    ]
    for key_id, thread_key, _, _ in BEATS:
        level_lines.append(
            "\t".join([
                key_id,
                thread_key,
                "1",
                "1",
                "Campaign",
                "Advice",
                "Camera Fly-bys",
                "0",
                "0",
                "false",
                "0",
                "false",
                "false",
                "none",
                "",
                "",
                "false",
                "false",
                "n",
                "flyby_advisor",
                "false",
                "",
            ])
        )
    write_tsv(r"db\advice_levels_tables\gupta_advice_levels.tsv", level_lines)

    # 3. text/db/!gupta_advice.loc.tsv
    loc_lines = [
        "key\ttext\ttooltip",
        "#Loc;1;text/db/!gupta_advice.loc\t\t",
    ]
    for key_id, _, title, body in BEATS:
        loc_lines.append(f"advice_levels_advice_item_title_{key_id}\t{title}\tfalse")
        loc_lines.append(f"advice_levels_onscreen_text_{key_id}\t{body}\tfalse")
    write_tsv(r"text\db\!gupta_advice.loc.tsv", loc_lines)


if __name__ == "__main__":
    main()
