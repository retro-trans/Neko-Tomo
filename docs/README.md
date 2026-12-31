# Neko Tomo English 0.8.0

The first public build includes the English startup notice, shorter Album titles, revised Phone labels, a cooking load workaround and shorter default words for new saves and consistent recognition replies. The audit covers 57,076 entries, including 596 graphics. The editorial counts below describe the earlier 0.2.0 review. See the [playtest report](playtest.md) for tested routes and remaining limitations.

**Existing English saves.** Earlier versions could store a default word without a terminator. This can show up as a repeated greeting. Installing the ZIP leaves existing saves alone. For isolated Azahar test profiles only, tools/copy_legacy_save.py accepts the path to a Rev 1 save_00.dat and a new output filename. It writes a separate file, refuses overwrites and replaces only matching old default field pairs with zero padding in the expected positions. Keep the original, use a duplicate profile and pair the copy with its corresponding system save and metadata. The helper cannot distinguish a custom entry identical to an old default. It has no hardware validation.

Supported input for the Japanese 3DS Rev 1 cartridge (CTR-P-BNFJ, 00040000001D0B00). No other edition, update or DLC has been verified. The 536870912-byte input has SHA-256
`aeb4d2a64cd784dc874821ead2afa3e725ca3b429e60a0c525f8123b90fadd38`.

## Use

For the public xdelta patch see [Apply](../README.md#apply). To recreate the target image, run `py -3.11 tools/build_cci.py` after building the local ZIP. The builder reuses original compression groups where possible, applies the IPS changes, repacks RomFS and rebuilds the integrity tables. Other partitions are relocated intact. Modified headers invalidate retail signatures. Use this image only with an emulator.

For local overlay tests only, the ZIP in work/output contains one title-ID directory. Extract that folder into a clean Azahar profile under `load/mods`. Keep both `romfs` and `exefs/code.ips` together. Boot the unmodified game. The game keeps its Japanese logo and displays an English tagline. Press A twice to start a new game. The first English line is “Mew... Mew...” after the intro. For the petting tutorial, rub gently across the forehead on the lower screen. To disable the patch, move the test mod directory out of that profile. Use a separate profile for testing.

## Reproduce in PowerShell

Run from the project root with Python 3.11. Use normal assertions enabled. The local source files and the test archive contain game data and must stay out of git.

~~~powershell
py -3.11 -m pip install pyctr keystone-engine psutil capstone Pillow etcpak texture2ddecoder
py -3.11 tools/prepare.py
py -3.11 -X utf8 tools/extract.py --write > work/files.tsv
py -3.11 -X utf8 tools/extract.py --verify > work/verified.tsv
py -3.11 -X utf8 tools/assets.py
py -3.11 -X utf8 tools/neko.py
py -3.11 -X utf8 tools/neko.py --write
py -3.11 -X utf8 tools/audit.py
py -3.11 -X utf8 tools/audit.py 'hourhand1.bin#70'
py -3.11 -X utf8 tools/strip_jp.py
py -3.11 -X utf8 tools/strip_jp.py --write
py -3.11 -X utf8 tools/media_index.py
py -3.11 -X utf8 tools/check_package.py
Copy-Item -LiteralPath 'Neko Tomo (Japan) (Rev 1).3ds' -Destination work/base.cci
Get-Content tools/replay.txt | py -3.11 -B -u tools/play_en.py new-run
~~~

Use a new run name each time. The emulator controller uses the local azahar-ai installation on M: and the headless build in E:/Projects/Azahar. The game copy is only for the emulator extension. The original stays read-only. Use the script basename plus .json in work/translation/en. When restoring from English-only .en.json exports, copy them back to .json before building. Re-extraction leaves translations in place. File hashes in work/glossary/source-hashes.json guard translated resources. The source index contains per-command fingerprints and is local only.

## Coverage

The 0.2.0 editorial pass covered 57,075 entries. Accuracy review compared the English to the source and checked speakers and branch context. Editing addressed voice, clarity and recurring terms. Proofreading checked the final wording, punctuation, line breaks and visible labels. Across those passes 8,853 entries changed.

The [script and table journals](editorial/) bind each decision to the displayed source and English. The [UI journal](ui-review.json) covers 596 graphics, 52 credit panes, 37 executable strings and the single gift name. Its fingerprints use the original asset or literal and the translated specification. Regenerate comparison sheets locally with `py -3.11 -X utf8 tools/review_ui.py`. After edits, rerun the build and audit. A missing or mismatched journal entry returns to pending. The package check requires all three review stages and matching readback.

See [sections.csv](sections.csv) for the latest rebuild totals by story and activity. The mapped column includes intact substitutions and punctuation-only dialogue. The variable_only and unchanged columns overlap. The english_words column counts fields with at least one letter outside control tokens. Coverage does not measure review or playtesting. [coverage.csv](coverage.csv) lists the corresponding files, including test scripts, system messages and supported UTF-8 tables. All 49,339 indexed script fields, 284 populated system messages and 6,767 fields in 36 UTF-8 tables are mapped. Chicken Stick is patched separately in script_present_table. The count also includes the developer test scripts and 393 variable-only script entries. UI work covers 512 graphics across 75 archives, 84 standalone textures, 52 credits panes and 37 executable strings. See [review.csv](review.csv) for per-entry review status. Matched means the entry passed the build comparison. It does not mean an editor checked it in its scene. Unchecked model candidates in work/source are excluded from the patch.

The original Japanese logo, credited personal names, some company names, brand marks, Japanese handwriting exercises and input codes are intentional. Voice, synthesis dictionaries, songs and sound streams are unchanged. The archive contains no separate movie files in the extracted manifest. Scenes under script/movie have English text. The opening and ending music and any speech without corresponding text have no new captions. Previously learned words can remain Japanese in existing saves.

The 293 records in missionTable.bin describe a different game's Sumikko expeditions and the ruby.bin reading dictionary includes unrelated battle vocabulary. Neither was identified as Neko Tomo player dialogue. Both remain unchanged, along with event-editor controls, lookup keys, voice cues and internal parameter descriptions. Unverified surfaces include runtime word combinations, the credits scroll, incidental text on 3D models, alternate paths and minigames. No real hardware test.

## Table handling

Run `py -3.11 -X utf8 tools/tables_utf8.py` to check the tables independently. The dumper checks original and rebuilt round trips, including variable-length resource paths. The first string in each talk_table_data record is a lookup key. Keep these keys and the seven-icon marker at record 228 unchanged. Keep the input codes in password_table unchanged for compatibility with the original Japanese codes. Only reward labels are localized. Strings marked as sample descriptions in the meal and bait data correspond to unfilled developer entries. Talk defaults are for new data. Previously learned words may already be stored in a save.

Unverified catalog names include costume_data 311, 312, 316, 317 and 452. The first four need a model check and the source color of the last appears to be a typo. The word-recognition replies in talk_table_data use a leading question mark after a presumed dynamic word. Check the completed sentence with both speakers. The plant guide describes fictional plants and keeps the game's jokes.
