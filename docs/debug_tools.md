# Debugging Neko Tomo

## Trace a displayed line

Run `py -3.11 -X utf8 tools/audit.py "pocket watch"` after building and indexing. Each row records the full path, command index, option number where applicable, byte offset in the source file, raw speaker ID, branch target, SHA-256, original and translated values. The verified field means package read-back only. The UI captures have separate frame and record references in work/ui/screens.json. The first cat is 0, the second 1, and narration normally 255. A setn command may override the visible name.

The Japanese Rev 1 RomFS level 3 starts at 0x2a5000. File coordinates are in work/files.tsv. Script commands use a little-endian 32-bit count and absolute offsets from the file start. Repeated offsets for empty entries are legal. act2 has a 13-byte prefix plus the length in byte 12. acth starts its string at 11. selc has a count at byte 6, then UTF-16LE strings terminated by two zero bytes followed by a one-byte target each. The system table has 1,074 slots including 790 absent (-1) slots. The builder regenerates offsets after changing lengths. It preserves all unrelated script bytes. Inline 0x000B commands carry ASCII identifiers and binary operands. Do not edit brace tokens. Unsupported controls need explicit decoding before their rows are translated.

## Runtime

The local wrapper creates an isolated profile, loads the archive, disables audio through the headless null sink, runs Vulkan with RPC at 127.0.0.1 port 45987 and starts paused. Run one session at a time. For interactive inspection run `py -3.11 -B -u tools/play_en.py inspect01`. Use the commands in tools/replay.txt individually or pipe the file. The controller accepts shot, advance, press, touch, save, load, regs, peek, break, clear, continue and quit. Never reuse a state after changing the build. Only the controller's own child process is stopped.

The English renderer modifies the ASCII CWDH bearings and advances in the font archive for choices. Dialogue uses separate 16-pixel panes with 20-pixel line spacing. For horizontal text, code.ips branches at 0x002E29DC to compute proportional advances. The origin correction at 0x002E28F0 centers pop-ups. Both use the same table at 0x00464600. The additional code fits the zero-filled end of the mapped code page after the declared text end 0x004644CC. Existing non-ASCII handling remains active. No additional allocations or memory expansion. The code assumes Rev 1 pane layout and current field offsets. No real 3DS tests. Other contexts, longer substitutions, mixed text, vertical text, user input, and different revisions remain risks. Use only the verified revision.

To inspect positions, save a checkpoint before a dialogue line, set `break 0 0x002E29B0`, advance to the line, use `regs 0`, then inspect r0 + 0xD4 for the string pointer and r0 + 0x28 for X. r4 + 0xEC points to the pane array. Clear the breakpoint with `clear` before resuming. Never write to the array, saves or input buffers. For a crash, check user/log/azahar_headless_log.txt in the test profile.

A long hourhand1#32 and systemtext#426 in earlier trials caused null or invalid pane reads near 0x002E31E4. Reproducible on the first garden narration and first Bond tutorial respectively. The build uses conservative limits of 49 displayed dialogue characters across two lines, budgeting 12 for a learned word, and 72 literal characters for system prompts. Width warnings start above 300 pixels for dialogue and 190 for choices. These estimates do not guarantee arbitrary names will fit. Minigames and other text surfaces need separate measurement. Offline state parsing, hot reload and direct scene injection have not been implemented.

## 0.1.0 test scope

The check profile reached frame 69238 without a guest exception. The route covers new game, first petting, first answer, invitation indoors, chicken stick, learned thanks, names, Bond Meter, the second story event, the invitation to live together and the three-way petting prompt through the Pet unlock. Earlier trial en2 also exercised the second answer to the first question from a checkpoint. Headless keyboard input always returned AZAHAR. The original Japanese voice path has not been evaluated. Most choices, later scenes, minigames, communications and endings are untested. The visible Yes button, Auto and tutorial graphics are still Japanese.

## Ordinary save and Continue

Run `Get-Content tools/save-route.txt | py -3.11 -B -u tools/play_en.py save01` and wait for exit. This replay includes stroking the second petting screen at y=149, leaving with B, selecting the gear, Y and confirming. The savecheck profile displayed systemtext#76 at frame 72402 and the successful save at 76017. The game wrote save_00.dat (50568 bytes) and save_Sys.dat (263 bytes).

Run `py -3.11 -B -u tools/play_en.py load01 save01` to copy those ordinary saves to a new test profile. Advance 1270, tap A, advance 150, press A for six frames and advance 550. The confirm profile showed an English greeting at frame 1978, then returned to the living room after pressing A and advancing 350. The same greeting exists in birthday#282 and restart#16. Changing restart alone left a Japanese greeting during an earlier trial. The two login files were added after the new-game replay, then the final ZIP was tested by cold boot with the copied save. No holiday event or alternate calendar date was tested. The learned expression reptb0 in restart#24 still needs contextual testing. The stock custom glyph 0x8613 is preserved without interpreting its visual meaning.

## 0.2.0 checks

Use tools/save-route.txt with a fresh profile named save020. The ordinary save completed at frame 76017. Run `Get-Content tools/episodes.txt | py -3.11 -B -u tools/play_en.py story020 save020` for a fresh boot into the garden scene. Shots 11 and 17 cover hourhand3 commands 42, 63 and options 64. Shot 20 originally showed a Japanese suffix. The guides020 replay confirmed the replacement -chan in the same spot after changing call_name_table. See work/ui/screens-020.json for captures. This replay does not exercise all branches or guarantee long names fit.

Run tools/tables_utf8.py to compare unchanged UTF-8 records byte for byte, validate the translated field set (flat index = row times strings per row plus column, counting from zero) and inspect resulting lengths. tools/buttons.py uses Windows Trebuchet Bold and writes native texture payloads in memory. tools/inspect_ui.py accepts a regular expression followed by archive stems. Audit compares complete rebuilt archives to the ZIP. Verify fixed buffer limits on hardware before distribution. The new records can change file sizes. No extra memory has been requested.

The run020b replay at 5,793 mapped script fields reached the save confirmation. A cold boot in reload020b using the ordinary save reached hourhand3#64 and #81 with both choices and the romanized suffix visible. The remaining tutorials, login variants and expanded substitutions were added afterward. Long-name, calendar and alternate branch testing remains open.

## Garden review, build 0.2.0

Compared all 57 fields of hourhand3 against the source, including the prior household invitation in hourhand2 and the opening question in hourhand4. The first kitten wants to help despite feeling territorial. The newcomer asks politely. The repeated name in #78 and the growling sound mistaken for a name at #101 are intentional. Kept the nickname pronunciation “nyame” for the first kitten. The editorial pass clarified the raised voice in #81 and the speaker in #167, lengthened the rumble at #185 and made #219.1 a direct check with the first kitten. Reviewed the revised lines for meaning and punctuation. The saved-game replay used the first choices and the headless keyboard returned the same name for everyone. The second response at #219 and long distinct names still need playtesting. Player suffix in #216 remained Japanese.

## Cooking route, 0.2.0

After creating a save with tools/save-route.txt, use a new test profile for each replay. The second argument is the profile holding that save.

~~~powershell
Get-Content tools/after-meal.txt | py -3.11 -B -u tools/play_en.py meal020 run020b
~~~

On the muted meal020 replay, frame 46195 reached minutehand0301 after serving Kitty Rice. See work/ui/screens-020.json for captures. Earlier English versions of system slots 436 through 439 stalled the minigame on load. Testing the system file alone reproduced this and the Japanese file cleared it. Keep the shortened prompts and replay cooking after edits. The keyboard supplies AZAHAR automatically. See the new-save check below for the player suffix.

## Catalog and new-save check

The first mission translation stalled at the cooking load screen on mission020 and mission020b. Removing meal_table failed to resolve this. Removing dream_mission alone let the game proceed in kitchen2. Shortening just the longest messages was insufficient in kitchen3. The catalog020 run passed with the additional tables in place. This suggests a sensitivity to text size or memory layout, but the precise cause remains unverified. The current mission titles, confirmations and hints are kept within 15, 49 and 40 stored characters. Replay after further changes.

The catSave020 profile reached the ordinary save dialog on shot 17 with 31 English binary tables. The catMeal020 run on the 8,398-field patch started from that save, showed AZAHAR-san at shot 51, completed cooking and reached the next conversation by shot 109. Existing saves from before talk_table_data was patched can retain the original suffix. Preserve those saves. No save migration was attempted.

~~~powershell
Get-Content tools/save-route.txt | py -3.11 -B -u tools/play_en.py freshA
Get-Content tools/after-meal.txt | py -3.11 -B -u tools/play_en.py freshB freshA
~~~

## Handwriting

The prompts retain the specific kana to copy. Dialogue gives English meanings and refers to the strokes of Japanese characters. Test tracing, erasing and undoing on the touch screen and with the Circle Pad and X. Input recognition has not been verified.

## Test scripts

talktest7#5 has a garbled Japanese motion label. The two preceding moti commands use index 2, so the label reads “Motion 2” pending observation. teach47 mixes overseas places with a reference to Japan. The answer uses the learned place without a country qualifier. Empty narration, blank replies and commands with only substitution tokens stay intact. Early acth speech demos begin the col1 control at offset 9. Preserve the 19-byte prefix. Speech synthesis and the in-game editor for learned words have not been playtested in English.

### Pending checks for 0.2.0

- In costume31, command 42 addresses the princess using the same name slot as the prince at 35. The original slot is preserved. Check the scene before considering any change to the substitution.
- Costume74 uses Japanese bug names and number words for the eight, nine, ten pun. Check readability with player-selected names. Costume1 adapts the camel joke with an English pun.

### 0.2.0 text and UI checks

Use `py -3.11 -X utf8 tools/check_package.py` after the audit and clean English export. It checks ZIP integrity, the manifest of modified files, both byte alignments for runs of kana in script and system text, export parity and the review tracker. The kana check alone cannot detect isolated characters, kanji or art. Run `py -3.11 -X utf8 tools/media_index.py` for [media.csv](media.csv). It checks the original command order and cue IDs of 16 engine-driven scenes and inventories separate sound files. Scene timing is controlled by native commands and player input.

The graphics tools support RGBA4, RGBA8, ETC1 and ETC1A4. For a native preview use `py -3.11 -X utf8 tools/textures.py --english daily_icon gardening_guide mg02_guide sugoroku_guide`. In `tools/panels.py`, boxes reserve space for the game's own counts, names and cursors. Test the month count, hint header, move counter and photo score when unlocked. The small picture-book tabs use F and T for flowers and trees.

The Japanese Rev 1 executable patch preserves its size. Each localized string is checked against the original UTF-16 fingerprint and fits its original allocation, including the existing terminator. Test keyboard errors, StreetPass text, minigame reactions and activity labels on hardware. The VWF assembly is unchanged. The scrolling credits layout grows its DARC by 896 bytes after alignment. All other member bytes, including animations, are checked against the input to the repacker. Hardware memory headroom for this archive is unverified. The Credits command was absent on the early save. Test scrolling, alignment and final exit with a normally completed save.

The continued game route uses the ordinary save from the petting tutorial. Each invocation needs an unused run name. The emulator runs with null audio output.

~~~powershell
Get-Content tools/save-route.txt | py -3.11 -B -u tools/play_en.py pet-test
Get-Content tools/home-route.txt | py -3.11 -B -u tools/play_en.py home-test pet-test
~~~

The two title states use different textures. Check both the Start animation and the static Continue screen. The first preview had overlapping letters and reverted to Japanese after Start. The English tagline now shares the same arc across both states. The branded logo remains intact. In minutehand2311, choices 30.0 and 30.1 lead to a direct answer or an English pun on “always” and “all ways” in place of a tea-slurping pun.

The first Chat menu after minutehand0301 shows topic_table_00 entries 2, 70 and 292 on the test save. Capture 127 of home020 originally displayed “Teach Us! / Thanks”, “Favorite / Conveni” and “Teach Us! / Have a”. Each cut occurred after 16 characters including the line break. All 1,065 static topic labels are now limited to 16 characters, two lines and an estimated maximum of 122 pixels per line. The last measurement uses the patched ASCII width table. It is an estimate for unexpanded tags. A long saved word or name can still push a topic past the limit. Keep the runtime substitutions. Check the player-dependent nickname, room, watch and cooking entries with long saves. A number after a chat topic indicates a follow-up. An asterisk after an item denotes the forced version.

### 0.2.1 editorial build

Japanese Rev 1, work/base.cci, title 00040000001D0B00. Muted Vulkan headless replay using the two routes above. The fresh profile pet021 showed [the control guide](../work/ui/pet021-1.png) at frame 70410 and saved at 76017. The initial home021 run timed out on the first advance. Raised the controller timeout from 90 to 240 seconds and retried with another isolated profile and the same ordinary save. No game timing changes.

The successful reload021 run displayed Continue at frame 1422 and Home at 2334. Checked family level 3 at 25575, cooking at 27605, serving at 29229 and the post-meal question at 35379. At 52851, [Cat Chat](../work/ui/reload021-127.png) showed After Meals, Fave Mini-Mart and Say Take Care! in full. Selecting the first topic led to the [learned answer](../work/ui/reload021-136.png) at 56595. The [capture index](../work/ui/screens-021.json) records frame numbers and approximate rectangles. The emulator supplied AZAHAR for names and words.

Pending gameplay checks include long saved substitutions, consultation400-423 choices, the two corrected replies in serve_ab10 and wordteach048, the givegiftb16 command 21 marker, costume colors, minigame bonus panels and the credits scroll. Static review does not establish full branch coverage or hardware compatibility.


## Playtest through 0.2.7

The [playtest report](playtest.md) records the isolated, muted azahar-ai sessions and playtest-retro-trans-game gallery. Input timing matters. Compare final-route.txt with timing.txt and home-check.txt, always on a fresh boot of each package. Avoid reusing emulator states across builds. The 0.2.4 workaround changes only how dream_mission.bin is packed. The stall recurred with subsequent talk table changes even with the same total byte count. Run the three routes again after table edits. Matching the ZIP member sizes alone is insufficient. Inspect Mission titles and all substitutions once unlocked. Verify cooking, saving and mission loading on hardware before claiming compatibility.

For doubled words, inspect the test profile's 50,568-byte save_00.dat. The observed start for topic n, variant j is 6466 + 168*n + 56*j, with n zero-based and j in 0..2. Check the 22-byte UTF-16LE display field for its terminator before the adjacent text. tools/copy_legacy_save.py reads an old file and requires a new destination. It has no in-place mode. Only use on disposable copies and retain the matching save_Sys.dat and metadata. Verified with cold023 copied into fixedcopy025, then booted through copy025. Fresh025 supplies an independently initialized comparison.
