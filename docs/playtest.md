# Early playtest

The local playtest used the Japanese Rev 1 3DS image in headless Azahar 8572aa540 with Vulkan, muted audio, isolated save copies and no cheats. The 2,583 screenshots, raw logs, game data and save files stay in the local workspace.

On 0.2.3 the second kitten joined the family at Level 3. Both kittens ate Kitty Rice and learned a phrase. The first three Cat Chat topics cleared and the next episode opened. Letting the timer expire gave zero points and still allowed serving. A retry from the cooking checkpoint scored 659. Grilled Fish and Toast also worked.

## Checks repeated on 0.2.7

| Problem | Result |
| --- | --- |
| Japanese startup notice | English text appeared on boot. The game logo is unchanged. |
| Phone inventory labels obscured by icons | Labels were readable before and after opening the Album. |
| Album title truncated at 16 characters | The list and preview both showed A Garden Hello in full. |
| Kitty Rice loading stall | Both previously failing input sequences reached serving. A third route from an ordinary save continued into post-meal dialogue. The cause is unknown. Repeat all three tests after resource edits. |
| Run-on evening greeting | The greeting appeared once on a separately corrected save copy. A new 0.2.5 save had properly terminated defaults in all 180 affected slots. Installing the ZIP does not update old saves. |

The emulator supplied AZAHAR for keyboard input. Long names, later episodes, locked menus including Missions, other input timings and real hardware remain unverified. Please report the game revision, build version, save history and steps leading to a problem.
