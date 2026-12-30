"""Local index and read-back audit. Never commit the source index."""

from neko import *
import csv, tables_utf8, buttons
import editorial

db = root / "index.jsonl"


def digest(b):
    return hashlib.sha256(b).hexdigest()


def audit():
    tracker = Path("docs/review.csv")
    with tracker.open(encoding="utf8") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames
        old = {r["id"]: r for r in reader}
    results = []

    reviewed = editorial.decisions()
    ui = json.loads(Path("docs/ui-review.json").read_text("utf8"))
    assert tuple(ui["stages"]) == editorial.stages
    controls = {k: (s, t) for k, s, t in ui["rows"]}
    assert len(controls) == len(ui["rows"]) == ui["examined"]
    def track(key, src, en_text, source=None):
        value = digest(en_text.encode())
        previous = old.get(key, {})
        if (
            previous.get("source_sha256") == src
            and previous.get("translation_sha256") == value
        ):
            results.append(previous)
        else:
            results.append(
                dict(
                    zip(
                        headers,
                        [
                            key,
                            src,
                            value,
                            "pending",
                            "pending",
                            "pending",
                            "matched",
                            "",
                        ],
                    )
                )
            )

        row = results[-1]
        row.update(dict.fromkeys(editorial.stages, "pending"))
        if source is None:
            if controls.get(key) == (src, value):
                row.update(dict.fromkeys(editorial.stages, "reviewed"))
        else:
            editorial.apply_decision(reviewed, row, source)

    counts = collections.Counter()
    sections = collections.defaultdict(collections.Counter)
    pending = collections.Counter()
    report = ["file,extracted,translated,roundtrip"]
    with zipfile.ZipFile(out) as z, db.with_suffix(".tmp").open(
        "w", encoding="utf8"
    ) as dst:
        for f in [root / "systemtext.bin", *sorted((root / "script").rglob("*.bin"))]:
            path = f.relative_to(root).as_posix()
            b = f.read_bytes()
            sysmsg = path == "systemtext.bin"
            parse = system if sysmsg else unpack
            rows = parse(b)
            parts = [] if sysmsg else chunks(b)
            assert (sysbuild(rows) if sysmsg else rewrite(b, rows)) == b, path
            tf = en / (f.stem + ".json")
            t = json.loads(tf.read_text("utf8")) if tf.exists() else {}
            patched = z.read(title + path) if title + path in z.namelist() else b
            expected = rows | {k: expand(v, rows[k]) for k, v in t.items()}
            assert parse(patched) == expected, path
            assert patched == (sysbuild(expected) if sysmsg else rewrite(b, expected))
            report.append(f"{path},{len(rows)},{len(t)},equal")
            for i, part in enumerate(parts):
                if part[2:6] not in [
                    b"act2",
                    b"acth",
                    b"selc",
                    b"qsel",
                    b"asel",
                    b"mnit",
                    b"iprt",
                    b"setn",
                ]:
                    pending[part[2:6].decode("ascii", "replace")] += 1
            for k, v in rows.items():
                i = int(k.split(".")[0])
                z0 = parts[i] if parts else b""
                op = z0[2:6].decode() if z0 else "system"
                counts[op] += 1
                counts[op + "_en"] += int(k in t)
                if not sysmsg:
                    group = sections[path.split("/")[1]]
                    group["fields"] += 1
                    group["mapped"] += int(k in t)
                    if k in t:
                        group["variable_only"] += int(
                            bool(re.fullmatch(r"(?:\{[^}]+\}\s*)+", t[k]))
                        )
                        group["unchanged"] += int(expected[k] == v)
                        group["english_words"] += int(
                            bool(re.search("[a-zA-Z]", re.sub(r"\{[^}]+\}", "", t[k])))
                        )
                a, x = next(((a, x) for key, a, x in fields(z0, i) if key == k), (0, 0))
                offset = struct.unpack_from("<I", b, 4 + 4 * i)[0] + a
                obj = dict(
                    id=f"{path}#{k}",
                    offset=offset,
                    kind=op,
                    speaker=z0[6] if op.startswith("act") else None,
                    target=z0[x + 2] if op in ("selc", "asel", "qsel") else None,
                    sha256=digest(z0 or v.encode(enc)),
                    jp=visible(v),
                    raw=v,
                    en=t.get(k),
                    verified=k in t,
                )
                dst.write(json.dumps(obj, ensure_ascii=False) + "\n")
                if k in t:
                    track(obj["id"], obj["sha256"], t[k], obj["jp"])
        for path, data in tables_utf8.changes(root):
            assert z.read(title + path) == data
            stem = path.removeprefix("binary/").removesuffix(".bin")
            source = tables_utf8.parse(
                (root / path).read_bytes(), tables_utf8.specs[stem]
            )
            strings = json.loads(
                (tables_utf8.folder / (stem + ".json")).read_text("utf8")
            )
            report.append(
                f"{path},{sum(bool(s) for s,_ in source)},{len(strings)},equal"
            )
            for k, v in strings.items():
                s, m = source[int(k)]
                tags = iter(range(100))
                visible_source = re.sub("<[^>]+>", lambda m: "{" + str(next(tags)) + "}", s)
                track(path + "#" + k, digest(s.encode() + bytes(1) + m), v, visible_source)
        for path, data in buttons.changes(root):
            assert z.read(title + path) == data
        for filename in ("labels", "standalone", "credits"):
            specs = json.loads(Path(f"work/ui/{filename}.en.json").read_text("utf8"))
            for key, spec in specs.items():
                path = {
                    "labels": f"lyt/{key}.arc",
                    "standalone": f"lytTexture/{key}.bclim",
                    "credits": "lyt/staff_rool.arc",
                }[filename]
                src = digest((root / path).read_bytes())
                ui_fields = spec if filename == "labels" else {key: spec}
                for field, value in ui_fields.items():
                    track(
                        path + "#" + str(field),
                        src,
                        json.dumps(value, ensure_ascii=False),
                    )
        ips = z.read(title.split("/")[0] + "/exefs/code.ips")
        assert ips[:5] == b"PATCH" and ips[-3:] == b"EOF"
        p = 5
        records = {}
        while p < len(ips) - 3:
            pos = int.from_bytes(ips[p : p + 3], "big")
            n = int.from_bytes(ips[p + 3 : p + 5], "big")
            assert n and pos not in records
            records[pos] = ips[p + 5 : p + 5 + n]
            p += 5 + n
        assert p == len(ips) - 3
        for key, (src, t) in json.loads(
            Path("work/ui/literals.en.json").read_text("utf8")
        ).items():
            assert records[int(key, 16)].decode("utf-16-le").rstrip(chr(0)) == t
            track("code#" + key, src, t)
        for key, data in tables().items():
            assert z.read(key) == data
        track(
            "binary/script_present_table.bin#0",
            digest((root / "binary/script_present_table.bin").read_bytes()),
            "Chicken Stick",
        )
    with tracker.with_suffix(".tmp").open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(results)
    tracker.with_suffix(".tmp").replace(tracker)
    db.with_suffix(".tmp").replace(db)
    Path("docs/coverage.csv").write_text("\n".join(report) + "\n", "utf8")
    Path("docs/commands.json").write_text(json.dumps(pending, indent=2), "utf8")
    total = sum(sections.values(), collections.Counter())
    with Path("docs/sections.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f)
        columns = [
            "fields",
            "mapped",
            "missing",
            "variable_only",
            "unchanged",
            "english_words",
        ]
        w.writerow(["section"] + columns)
        for name, row in [*sorted(sections.items()), ("TOTAL", total)]:
            row["missing"] = row["fields"] - row["mapped"]
            w.writerow([name] + [row[k] for k in columns])
    print(total)
    print(counts, "files", len(report) - 1)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        audit()
    else:
        for line in db.open(encoding="utf8"):
            obj = json.loads(line)
            if (
                sys.argv[1] in obj["id"]
                or sys.argv[1] in obj["jp"]
                or sys.argv[1] in (obj["en"] or "")
            ):
                print(line.strip())

