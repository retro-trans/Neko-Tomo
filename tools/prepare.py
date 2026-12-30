"""Initialize missing working copies without replacing translations in progress."""
from pathlib import Path
from shutil import copyfileobj

root = Path("work/translation/en")
exports = sorted(root.rglob("*.en.json"))
if not exports:
    raise SystemExit("Run this from the repository root with the English exports present.")
created = 0
for source in exports:
    target = source.with_name(source.name.removesuffix(".en.json") + ".json")
    if target.exists():
        continue
    with source.open("rb") as src, target.open("xb") as dst:
        copyfileobj(src, dst)
    created += 1
Path("work/output").mkdir(parents=True, exist_ok=True)
print(f"Created {created} working files from {len(exports)} exports.")
