from pathlib import Path
import argparse, sys, zipfile

sys.path.insert(0, "M:/Moved/.codex/skills/azahar-ai/scripts")
import play

s = play.Session(
    argparse.Namespace(
        game=Path("work/base.cci"),
        root=Path("E:/Projects/Azahar"),
        exe=None,
        out=Path("work/emulator") / sys.argv[1],
        seed=[],
        timeout=240,
    )
)
with zipfile.ZipFile("work/output/NekoTomo-0.8.0.zip") as z:
    z.extractall(s.home / "load/mods")
if len(sys.argv) > 2:
    import shutil

    src = Path("work/emulator") / sys.argv[2] / "user/sdmc"
    for name in ("save_Sys.dat", "save_00.dat"):
        (save,) = src.rglob(name)
        dest = s.home / "sdmc" / save.relative_to(src)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(save, dest)
    (meta,) = src.rglob("00000001.metadata")
    shutil.copy2(meta, s.home / "sdmc" / meta.relative_to(src))
raise SystemExit(s.run())
