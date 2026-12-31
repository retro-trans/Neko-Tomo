# Changelog

## 0.8.0 • First public release

- Packaged the reviewed 0.2.7 English text and UI as a full xdelta from the Japanese Rev 1 3DS cartridge dump. The output is a standalone CCI for Azahar. No earlier public patch or DLC is required.
- Verified all 8,733 RomFS files, the modified executable and the three other partitions. Checked the opening, Family Level 3, Kitty Rice and post-meal dialogue in muted headless Azahar. Real hardware and later episodes remain untested.
- Target SHA-256 `037ea545c5946a245e368bb3708fd46b10d36d318baa421ac96bccab818cf08f`. See the [release](https://github.com/retro-trans/Neko-Tomo/releases/tag/v0.8.0) for the manifest and checksums.

## 0.2.7 • Local playtest

- Standardized the remaining 120 matching recognition replies on “I remember!” and retained the saved-word limit. Both previously stalled routes reached serving and an ordinary save replay continued through the post-meal dialogue. Verified the Phone, Album, notice and repaired greeting again. The exact reason cooking loads differently across table layouts and input timings remains unknown.
- Full rebuild matched the test ZIP byte for byte. Verified 3,300 members, 57,076 entries in all three review passes and the standalone 0.2.6 xdelta restore. SHA-256 `fc737ae71af2950885137a5a432fa84da2f919f0a20b24dc7f7f98fd6bcebe33`. See the [playtest report](playtest.md) for evidence and scope. No hardware test or publication.

## 0.2.6 • Local diagnostic build

- Changed 88 repeated recognition replies to “I remember!” and restored the talk table to its 0.2.4 byte count while keeping the shorter defaults. The identical data in the align025 deployment still stalled at the checkpoint trigger. This rules out matching file size as a sufficient fix. The same stall also recurred on 0.2.5 with and without checkpoint restores.
- Verified 3,300 ZIP members and all 57,076 reviews. SHA-256 `519472479f5b154d7434b9d0750e2d95d8a0ed7abbfc325729592a782c07a2ce`. Verified the 0.2.5 xdelta restore.

## 0.2.5 • Local playtest

- Fixed 60 overlong default words in talk_table_data after reproducing a doubled evening greeting on two cold boots. Limited saved defaults to ten UTF-16 units plus a terminator. Updated the review records and exports. Confirmed 180 initialized slots in a new save. The optional copy-only Azahar test helper corrected 178 matching slots in an older test copy and left both changed entries alone. The original save is untouched. Existing saves do not automatically adopt the shorter defaults.
- Verified 3,300 ZIP members and 57,076 reviewed entries. Only the talk table changed from 0.2.4. SHA-256 `c42ef7871eb01653d70b0840924da4c2d010b29bead705f5844dc4533a100c14`. Confirmed the 0.2.4 xdelta restores its original ZIP. Local only. See the [playtest report](playtest.md).

## 0.2.4 • Local playtest

- Reproduced a Kitty Rice loading stall with and without checkpoint restores. Isolated the trigger to dream_mission.bin. Packed the English mission table with native full-width spaces and reflowed it without changing the wording. The original checkpoint route and both ordinary save routes advanced into cooking. The engine cause, live mission layout and real hardware behavior remain unverified.
- Verified 3,300 ZIP members and 57,076 reviewed entries. Only the mission table changed from 0.2.3. SHA-256 `5f02e7526ffbcd24003dca306c1f80a8bf9359082e782e2229f5d39681dcae29`. Confirmed the 0.2.3 xdelta restores its original ZIP.

## 0.2.3 • Local playtest

- Moved left-column inventory labels away from the phone's item sprites and covered the full height of the old text. Verified all ten labels before and after reaching Family Level 3. Rechecked the Album and startup notice. Tested the cooking failure and recovery, three dishes and three Cat Chat topics in muted headless Azahar. See the [playtest report](playtest.md) for evidence and limitations.
- Verified all 3,300 ZIP members and 57,076 reviewed entries. SHA-256 `89a65bb25a62d4650e397784ae8822849ab2bff3c458ca951ad6ef4aa9ecf7b6`. Verified 0.2.1 and 0.2.2 standalone xdelta restores. No real hardware test or publication.

## 0.2.2 • Local playtest

- Translated the startup notice and preserved the publisher and developer logos. Shortened 18 Album titles to fit both 16-character panes. Kept full episode cards and added a length assertion. Revised Phone inventory placement. The first replay showed residual label fragments and sprite collisions, corrected in 0.2.3.
- SHA-256 `90a717993359d52999a352d4ff6db3d30afe2dc472267dca7753b0d59ba8b609`. Both builds retain the existing VWF, code patch and native texture sizes.

## 0.2.1 • Local editorial build

- Verified 3,299 ZIP members and 57,075 matched entries. SHA-256 `41e3e7df946fa3d689802fc203b421ecfe705bc636aee5c17ca060245b689371`. Tested fresh play and cold Continue in muted Azahar through Kitty Rice, Cat Chat and a learned response. See [capture index](../work/ui/screens-021.json). No hardware test or public release.

- Completed accuracy review, editing and proofreading for all 57,075 entries from 0.2.0. Revised 8,322 script entries, 43 system messages, 449 table fields and 39 graphics or executable strings. See the [tracker](review.csv) and [UI review](ui-review.json).
- Matched item names and objectives to the menus. Adapted the soundalike game for English and checked dialogue against learned-word defaults. Corrected the petting instructions, Basic Seed, target rank, shared chat requests and several photo labels. Checked all 595 graphics against native texture renders.
- Fixed a variable collision in table auditing. Changed the audit to clear stale review status and the package check to require all three passes. Verified the standalone 0.2.0 xdelta by restoring the original ZIP and matching its SHA-256.

### Editorial milestones

- Reviewed 284 system entries, revised 43 and aligned five episode graphics with the story list. Checked rendered graphics separately from gameplay.
- Added [review records](editorial/) with source and final text hashes. Local automated suggestions have no approval authority.
- Checked all family milestone, branch, changing word and collaboration scripts. The first 2,718 entries through consultation204 include 627 revisions counting the system entries. Restored who performs learned actions, corrected the direction of requests and checked the timing of replies across text boxes.
- The package audit now imports review decisions only when both the displayed source and final English match the journal. Run `py -3.11 tools/editorial.py progress` to verify the working files before building.
- Verified 6,018 entries and 1,211 revisions through the first part of continuance075. Completed consultation scripts and checked callbacks about the fence, Catwal, the photo contest and Word Chain. The consultation choices about imagining options and setting their order still need an in-game check.

- Verified 11,218 entries and 2,371 revisions through the start of derivation104. Completed the remaining continuance, cooking and day-count scenes. Aligned cheer choices with their stored words, corrected movie casting questions and checked who names the superhero move.

- Verified 15,618 entries and 3,229 revisions through January, February and the start of March. Finished the learned-word conversations. Corrected the recipient of a book recommendation, a pronoun on the girl branch, the detective show title and the recurring birthstone introduction. Checked Winter Word Chain links. Two stored suggestions exceeded the assumed twelve-character expansion and were shortened.

- Verified 18,318 entries and 3,524 revisions through June and the opening of July. Checked the Spring and Rainy Word Chain paths, restored the May 7 date on the scientists branch and adjusted the counting joke on Chicken Day.

- Verified 22,418 entries and 4,060 revisions through the beginning of feeling01. Finished calendar dialogue. Restored the subject in the Tanabata scene, matched the leaf answer in the tanuki quiz, and supplied the missing leaf question on the October 9 school route after checking the branch target. The English keeps the original command flow. See [October 9 review](editorial/20518-20617.json).

- Verified 24,018 entries and 4,351 revisions through the first five follow-up conversations. Checked all 30 initial conversations about feelings and daily life. Corrected references to the pair of kittens, the fruit in the celebration cake, and answers that no longer matched the English questions.

- Verified 26,518 entries and 4,779 revisions through the start of givegifta40. Finished the feelings follow-ups, free-time lines and all gifts from the kittens. Aligned patrol milestones with Town, Sea and Woods Patrol, distinguished the two kittens' contributions to handmade gifts, and corrected the achievement thresholds and portrait question.

- Verified 29,018 entries and 5,020 revisions through the opening of hourhand10. Finished gift scenes, checked the toy names against the choice branches and adapted the family wordplay for English.

- Verified 31,818 entries and 5,383 revisions. Finished the hourhand story, room themes, letters, login greetings and coat changes. Clarified whose watch travels, the time limit and the promise to return. Matched learned greetings to stored choices and checked the handwritten character hints. The fourth game in interior03 still refers to two different game slots, as in the source.

- Verified 37,218 lines against both source and translation hashes, including 6,239 revisions. Completed the family story through Forever Family. Matched the fence rescue, watches, photo album, goodbyes and reunion across scenes. Adjusted prefilled answers for sentences that use learned words.

- Verified all 49,623 script and system entries against the editorial journals, with 8,364 changes at this checkpoint. Corrected copied replies in the pork cutlet encouragement branch (serve_ab10) and the negative manga reaction (wordteach048) based on the surrounding choices. Preserved runtime fields and commands.

## 0.2.0 • Local English preview

- Final local archive SHA-256 `f221dca438703587ac48d395f5c54d7c7dfaeccb205d6d2fdb3268b979f21ee3`. Cold-loaded an ordinary save in muted Azahar. The 136-capture replay reached Cat Chat, confirmed that all three previously clipped titles fit, selected Say Thanks! and repeated the newly taught word. Compare [before](../work/ui/home020-127.png) and [after](../work/ui/topics020-127.png).

- Shortened or rewrapped 573 Chat topic labels after observing clipping at 16 characters on the first Cat Chat screen after Kitty Rice. Added the length and line-count checks to the table builder. Numbered related topics and marked forced variants with an asterisk. English-only export now skips rewriting unchanged files.

- Verified 3,299 ZIP members, 56,390 exported fields and 57,075 tracked records including UI and executable entries. The review ledger has 437 records with all three review stages recorded. All other entries still require editorial sign-off. Added an inventory of 16 scripted scenes with 172 native cue fields, plus the original audio resources. No separate caption track is included.
- Corrected the animated and static title taglines, hint header, monthly count, watering and photo counters, and cat-touch guide. Matched the word card to the NekoTube spelling. Revised the first-name thank-you and request to stay in minutehand0301. Verified new-game save and cold Continue in muted Azahar using local profiles.

- Completed the remaining daily chats through December 31. All 7,945 everyday fields and all 49,339 indexed script fields now have mappings. The system table has 284 populated messages. Included the Japan setting in the November 9 fire brigade dialogue.
- Translated 6,767 fields across 36 binary tables. Added the nested board-game item list, photo bonuses, word categories, dates, motion labels and minigame cards. Replaced sound-alike and look-alike pairs with English pairs where the Japanese wordplay would be lost.
- Added English UI to 511 archive graphics and 84 standalone textures, including the title tagline, menu tabs, daily goals, shops, room names, social features, photo and fishing controls, minigames and SD notices. Kept the original wordmark and kana to trace. Repacked 52 credits text panes and retained credited names. Translated 37 fixed strings in code.ips without increasing executable size. Included these assets in the review tracker.
- Adapted seasonal Word Chain rounds to English spelling, the shoe riddle to “cashew” and the Japanese hydrangea pun to “Flavor Rhino.” Haiku beat counts refer to Japanese. In the August 21 traffic-light quiz the source says both red and green mean go in the red branch. Corrected red to stop, consistent with the other branches. The dates refer to the in-game calendar.

- Mapped all 5,533 derivation fields, including family cheers, nicknames, follow-up questions and farewell phrases. Adapted the good deed / feed mix-up and the two kitty jokes in 188–189. Kept original variable references. In playtesting, compare the chosen and repeated names in 146–147 (0f then 0e), the disliked actions in 150–151 (96 then 95) and the character referenced in 195 (0e and 10).

- Filled all 3,547 continuance fields. Kept nickname suffixes and cafe names aligned with stored choices. Adapted the tricycle and cricket riddles, explained "ikura" in the sushi quiz and retained the N-ending loss rule in Word Chain. Cat trivia, folklore and household tips represent the game's characters and have not been fact-checked as advice.

- Mapped all 3,017 givegift fields, including the cats' reactions, naming choices and later conversations. Aligned collectible names with the gift list. Preserved the original ASCII string SKIP_KIZUNA_UP in givegiftb16#21. Check whether that dialogue field displays when choosing how to play with the giant bunny.

- Translated all 1,342 hourhand story fields, all 172 movie fields and 69 gardening and bait fields, all 389 tutorial fields, all 300 login fields, all 590 cooking fields across 26 conversations, all 130 family appreciation fields, all 5,457 minutehand fields through Forever Family (2311), plus recurring dialogue and choices. Filled all 284 populated system slots. Recurring text needs scene-specific review.
- Adapted the foreign-language quiz in minutehand2207 to French for English players. The Japanese voice track is unchanged and may use English here. Adapted the letter count joke in 2305 to “cats” and “loaf”.
- Completed all 1,280 change fields, including variable-driven rumors, quizzes and folk tales. Test learned-word combinations for grammar and clipping.
- Translated all 1,086 getgift fields, including handmade gifts, patrol rewards, guide completions and the Forever Family award.
- Translated all 2,292 consultation fields, including encouragement, recollections, choices, cheers and variable jokes. English wordplay is adapted and may land differently depending on stored vocabulary.
- Filled all 2,347 feeling fields, including the 30 follow-up conversations about previous answers. Check learned words in context, especially the wallet, school, wish and friendship branches.
- Filled all 2,609 serve fields for fish, massages, cooking, flowers and tea. Adapted the sea bream joke and the ray kite wordplay. The cats repeat folk beliefs about tea from the original dialogue.
- Filled all 324 branch, 704 word teaching, 197 interior, 251 daily, 196 collaboration, 511 letter, 468 appearance, 1,404 patrol, 997 talk, 1,520 matching outfit and NekoTube, 1,622 cat profile, 1,059 player profile and 1,861 test fields. The silent narrator fields in cr00 and open31 stay blank. Protected the shorter color header in 114 early talk fields. Test prompts include the original substitution commands and animation checks. The length check now counts each heart as a single glyph and reserves space for additional runtime strings.
- Extended extraction to 49,339 script fields. Added English for 584 stored answers, 222 static speaker names, 42 intertitles and names, and 105 additional responses. Kept dynamic speaker names and both choice metadata formats intact. Stored answers use at most 12 characters. Check recognition and voice playback on hardware.
- The first UI pass covered 24 event titles, 12 materials and 15 handwriting prompts. The initial table pass covered recipes, clothing, vocabulary, garden items, missions, furniture, videos, gifts, profiles, fish, name suffixes, topics, reactions and unlocks. Kept metadata and substitution tags intact.
- Added section counts separating variable-only fields from English text. Expanded the read-back audit and English exports. Verified ordinary save, Continue and the garden meeting on muted headless Azahar. Shortened four cooking instructions and mission text after loading stalls. Verified the player suffix on a fresh save. Older saves may retain Japanese terms. Repeated the fresh save and cold reload routes with stored answers and static speaker names enabled. Played through serving Kitty Rice and the next conversation. Replayed the cooking route after adding the handwriting graphics. No hardware test or publication. Archived 0.1.0 as a standalone xdelta with a verified restore.

## 0.1.0 • Local English preview

- Extracted and verified all 8,733 RomFS files against the Japanese Rev 1 image. Added a searchable index, DARC inventory, script and system table repackers, and per-file coverage.
- Translated and reviewed 246 script fields in 22 files, including 31 options, plus 50 system messages and Chicken Stick. The opening through the Pet unlock is the main tested route. The cat uses “nyame” while learning “name.” The two cats keep different levels of formality.
- Added a proportional ASCII font and ARM11 horizontal spacing and centering adjustments. Corrected two long prompts that exceeded the game's allocated character panes.
- Added a muted headless replay, glossary, in-game screenshots and local mod ZIP. Remaining Japanese includes title art, buttons, runtime honorifics, other scripts and system messages. No hardware verification or publication.
- Verified ordinary save and cold-boot Continue. Added both login greeting tables, including the holiday variants, after encountering a duplicate greeting.
