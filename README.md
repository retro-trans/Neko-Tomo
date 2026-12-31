# Neko Tomo — translation project

An English fan translation of **Neko Tomo** for Nintendo 3DS. The tools support the Japanese Rev 1 cartridge (CTR-P-BNFJ, title ID `00040000001D0B00`). Other revisions, updates, DLC and the Switch edition are untested.

## Contribute

Help us proofread the kittens’ dialogue, test later episodes and check whether long names fit on screen. Join the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP) or [open an issue](https://github.com/retro-trans/Neko-Tomo/issues). Tell us the patch version, what you selected and what happened. A screenshot of both screens helps. Keep game files and personal saves private.

## Play it

[Download Neko Tomo English v0.8.0](https://github.com/retro-trans/Neko-Tomo/releases/tag/v0.8.0). The patch covers dialogue, choices, menus, graphics and credits. Japanese voices, songs, the original logo and some input codes remain.

### Apply

In [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), choose **Automatic**, refresh the catalog and select your own clean, decrypted cartridge dump. Choose **Latest** and a new output file ending in `.cci`, then click **Patch**.

| Platform | Input | Patch |
| --- | --- | --- |
| 3DS | Japan Rev 1, CTR-P-BNFJ, decrypted `.3ds` | [NekoTomo-English-v0.8.0.xdelta](https://github.com/retro-trans/Neko-Tomo/releases/download/v0.8.0/NekoTomo-English-v0.8.0.xdelta) |

For manual patching use xdelta3 with your source filename.

```text
xdelta3 -d -s Japan.3ds NekoTomo-English-v0.8.0.xdelta NekoTomo-English-v0.8.0.cci
```

Both images are 536,870,912 bytes.

| File | SHA-256 |
| --- | --- |
| Original dump | `aeb4d2a64cd784dc874821ead2afa3e725ca3b429e60a0c525f8123b90fadd38` |
| Patched CCI | `037ea545c5946a245e368bb3708fd46b10d36d318baa421ac96bccab818cf08f` |

Back up your save, disable any earlier Neko Tomo mod and open the patched CCI directly in Azahar. Keep the original game. The rebuilt image is intended for emulation and is unsigned for stock hardware.

Old saves retain learned words. If a greeting repeats on an earlier English save, read the [save compatibility notes](docs/README.md) before trying the copy-only tool. Start fresh to use all corrected defaults.

## Check the translation

After building, compare an English line with its source locally in PowerShell.

```powershell
py -3.11 -X utf8 tools/audit.py 'hourhand1.bin#70'
py -3.11 -X utf8 tools/review_ui.py
```

The first command prints matching records with the speaker, script location and text. The second creates numbered UI comparison sheets under `work/source/editorial/`. Keep both outputs local. The [review tracker](docs/review.csv) records the three review stages and the result of reading the built text back.

## Translate it

Follow the [editing guide](docs/README.md). Put exactly one matching `.3ds` dump in the repository root. From that directory, run these commands after installing the prerequisites below.

```powershell
py -3.11 tools/prepare.py
py -3.11 -X utf8 tools/extract.py --write > work/files.tsv
py -3.11 -X utf8 tools/extract.py --verify > work/verified.tsv
# Edit the working .json files under work/translation/en, preserving keys and tokens.
py -3.11 -X utf8 tools/neko.py --write
py -3.11 -X utf8 tools/audit.py
py -3.11 -X utf8 tools/strip_jp.py --write
py -3.11 -X utf8 tools/check_package.py
py -3.11 -X utf8 tools/build_cci.py
```

Preparation creates missing working copies without replacing edits. Only commit the exported `*.en.json` translation files. Changed entries need a new accuracy review, editorial review and proofreading pass before the package check will pass.

## What is here

| Path | Purpose |
| --- | --- |
| [work/translation/en](work/translation/en/) | English script and table exports |
| [work/glossary](work/glossary/) | Terminology, voice guidance and source fingerprints |
| [work/ui](work/ui/) | English labels, layout notes and selected test screenshots |
| [tools](tools/) | Extraction, patching, UI rendering and checks |
| [docs](docs/) | [Coverage](docs/coverage.csv), [review records](docs/editorial/), [debugging notes](docs/debug_tools.md) and [playtest results](docs/playtest.md) |

## Using these tools

Use Python 3.11 on Windows with assertions enabled. UI rendering uses locally installed Trebuchet MS Bold and Yu Gothic Bold. The optional texture inspector uses Arial.

```powershell
py -3.11 -m pip install pyctr keystone-engine psutil capstone Pillow etcpak texture2ddecoder
```

Run `py -3.11 -X utf8 tools/neko.py` without `--write` to test packing without writing a ZIP. Emulator automation in `tools/play_en.py` requires a separate local Azahar controller and installation paths. It is optional for building.

## Do not sell this

Supply your own copy of the game. Forks, fixes and further translations are welcome for noncommercial use with credit. Original tools use PolyForm Noncommercial 1.0.0. Our translation and documentation use CC BY-NC 4.0. See [LICENSE.md](LICENSE.md) for attribution and exclusions.

## Credits

- **pow** — project lead.
- **OpenAI Codex** assisted with translation, editing, tooling and emulator testing.
- The project uses Azahar for testing, pyctr for 3DS data, Keystone for ARM assembly and Pillow, etcpak and texture2ddecoder for graphics. The game font and Windows fonts retain their original rights.
- The Japanese [3DS cover](https://books.rakuten.co.jp/rb/15612073/) in the repository preview belongs to the game’s rights holders.

## Status

All **57,076** tracked entries passed the recorded accuracy, editorial and proofreading checks. These counts include AI-assisted review. There is no separate human proofreading tally.

Testing reached Family Level 3, feeding both cats and completing the first three Cat Chat topics. The 0.8.0 image reached the post-meal dialogue in Azahar. Build 0.2.7 passed three cooking replays, including two sequences that had stalled. The cause remains unknown. Later episodes, locked menus and real hardware still need testing. See the [playtest results](docs/playtest.md) and [changelog](docs/CHANGELOG.md).
