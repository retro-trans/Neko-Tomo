"""UTF-8 event notices and short reactions, indexed by row."""

from pathlib import Path
import struct, re, json

specs = {
    "sugoroku/sugoroku_material": "board",
    "talk_select_data": "selection",
    "MG/MG04/bonus_score": 16,
    "MG/MG08/MG08_AlikeList": (2, 0),
    "MG/MG08/MG08_NameList": (10, 0),
    "talk_table_data": "topics",
    "seed_pot_table": [0, (21, 2, 48)],
    "present_table": [0, (17, 2, 56)],
    "costume_data": [(30, 1, 52)],
    "dream_mission": [1, 0, 59],
    "interior_table": [(18, 2, 48)],
    "service_present_table": [(2, 2, 56)],
    "interior": [(8, 1, 20)],
    "meal_table": (2, 2),
    "nyansta_bonus": "bonus",
    "talk_nuance_bar": "nuance",
    "password_table": "password",
    "nyantube_table": [5, 7],
    "mg_guide": 0,
    "memory_present_table": [1, 1],
    "user_profile": (7, 0),
    "recipe_table": [2, 0, 15],
    "cat_profile": (3, 0),
    "fish_data": (2, 112),
    "call_name_table": (3, 0),
    "topic_table_00": 9,
    "open_element": 28,
    "simple_talk": 3,
    "material_table": 109,
    "makeup_table": 8,
    "nyanstagram": 1,
    "costume_set": 3,
    "book_mission_table": 12,
    "interior_set": 0,
    "snap_bonus_data": 6,
    "hit_table": 0,
}
folder = Path("work/translation/en/tables")
selection_groups = (
    53,
    17,
    8,
    4,
    10,
    4,
    5,
    3,
    4,
    11,
    6,
    8,
    9,
    5,
    7,
    3,
    14,
    7,
    25,
    5,
    11,
    3,
    9,
    5,
    20,
    5,
    10,
    11,
    5,
    13,
    10,
    4,
    14,
    3,
    14,
    18,
    5,
    5,
    40,
    12,
    30,
    31,
    29,
    5,
    3,
    6,
    5,
    5,
    14,
    2,
    16,
)


def parse(b, n):
    if n == "board":
        assert b[:6] == bytes.fromhex("0c00ff00ff00")
        assert b[-7:] == bytes.fromhex("000b00010c0001")
        return parse(bytes([11, 0]) + b[6:-7], 2)
    if n == "selection":
        rows = []
        pos = 0
        for count in selection_groups:
            assert struct.unpack_from("<H", b, pos)[0] == count
            pos += 2
            for _ in range(count):
                end = b.index(0, pos)
                rows.append((b[pos:end].decode("utf8"), b[end + 1 : end + 4]))
                pos = end + 4
        assert pos == len(b)
        return rows
    # Normalize the nonstandard headers without touching variable metadata.
    if n == "topics":
        # First string is an engine lookup key used inside <...> tags.
        src = parse(b, [0, 2, 2, 2, 0, 0])
        rows = []
        for i in range(0, len(src), 6):
            (key, _), (category, meta), label, default, a, b_reply = src[i : i + 6]
            if i // 6 == 228:
                assert default[0] == chr(0x8613) * 7
                default = ("", default[0].encode() + default[1])
            rows.extend([(category, key.encode() + meta), label, default, a, b_reply])
        return rows
    if n == "password":
        return [
            (label, code.encode() + bytes(1) + tail)
            for (code, _), (label, tail) in zip(*[iter(parse(b, (2, 13)))] * 2)
        ]
    if n == "bonus":
        rows = parse(b[:2] + b[3:] + bytes(1), 16)
        return [
            (s, (b[2:3] if not i else rows[i - 1][1][-1:]) + tail[:-1])
            for i, (s, tail) in enumerate(rows)
        ]
    if n == "nuance":
        assert b[:2] == b"\x05\0"
        rows = parse(struct.pack("<H", 23) + b[2:] + b[:2], [5, 5, 4])
        assert all(meta[-2:] == b[:2] for _, meta in rows[2::3])
        return rows
    sizes = (
        n
        if isinstance(n, list)
        else [0] * (n[0] - 1) + [n[1]] if isinstance(n, tuple) else [n]
    )
    count = len(sizes)
    pos = 2
    rows = []
    for i in range(struct.unpack_from("<H", b)[0] * count):
        end = b.index(0, pos)
        extra = sizes[i % count]
        if isinstance(extra, tuple):
            before, paths, after = extra
            q = end + 1 + before
            for _ in range(paths):
                q = b.index(0, q) + 1
            extra = q - end - 1 + after
        rows.append((b[pos:end].decode("utf8"), b[end + 1 : end + 1 + extra]))
        pos = end + 1 + extra
    assert pos == len(b)
    return rows


def encode(rows, n):
    if n == "board":
        assert len(rows) == 11
        return (
            bytes.fromhex("0c00ff00ff00")
            + encode(rows, 2)[2:]
            + bytes.fromhex("000b00010c0001")
        )
    if n == "selection":
        parts = []
        pos = 0
        for count in selection_groups:
            parts.append(encode(rows[pos : pos + count], 3))
            pos += count
        assert pos == len(rows)
        return b"".join(parts)
    if n == "topics":
        src = []
        for i in range(0, len(rows), 5):
            (category, key), label, default, a, b_reply = rows[i : i + 5]
            if i // 5 == 228:
                assert not default[0]
                default = (default[1][:-2].decode(), default[1][-2:])
            src.extend(
                [
                    (key[:-2].decode(), b""),
                    (category, key[-2:]),
                    label,
                    default,
                    a,
                    b_reply,
                ]
            )
        return encode(src, [0, 2, 2, 2, 0, 0])
    if n == "password":
        return encode(
            [
                pair
                for s, code in rows
                for pair in [(code[:-14].decode(), b""), (s, code[-13:])]
            ],
            (2, 13),
        )
    if n == "bonus":
        return struct.pack("<H", len(rows)) + b"".join(
            t[:1] + s.encode() + bytes(1) + t[1:] for s, t in rows
        )
    if n == "nuance":
        return b"\x05\0" + encode(rows, [5, 5, 4])[2:-2]
    count = len(n) if isinstance(n, list) else n[0] if isinstance(n, tuple) else 1
    assert len(rows) % count == 0
    return struct.pack("<H", len(rows) // count) + b"".join(
        v.encode() + bytes(1) + meta for v, meta in rows
    )


def checked_value(key, k, jp, text):
    if key == "topic_table_00":
        # The Chat pane clips at 16 characters including the line break.
        assert len(text) <= 16 and text.count("\n") <= 1, (key, k, text)
    if key == "dream_mission":
        assert len(text) <= (15, 49, 40)[int(k) % 3], (key, k, text)
    if key == "talk_table_data" and int(k) % 5 == 2:
        # Saved words have 11 UTF-16 units including the terminator.
        assert len(text.encode("utf-16-le")) <= 20, (key, k, text)
    tags = re.findall(r"<[^>]+>", jp)
    assert re.findall(r"\{\d+\}", text) == [
        "{" + str(i) + "}" for i in range(len(tags))
    ]
    assert text.count("{icon8613}") == jp.count(chr(0x8613))
    value = text.replace("{icon8613}", chr(0x8613))
    for i, tag in enumerate(tags):
        value = value.replace("{" + str(i) + "}", tag)
    assert len(re.sub("<[^>]+>", "X" * 12, value.replace("\n", ""))) <= (
        {
            "open_element": 49,
            "dream_mission": 100,
            "talk_table_data": 52,
            "meal_table": 49,
            "seed_pot_table": 80,
            "present_table": 80,
            "cat_profile": 100,
            "nyantube_table": 85,
            "fish_data": 82,
            "user_profile": 90,
            "memory_present_table": 72,
            "recipe_table": 48,
        }.get(key, 34)
    ), (key, k, value)
    assert "\0" not in value
    return value


def mission_layout(text, field, widths):
    """Use native word spacing in this table only. Reflow long lines."""
    limit = 156 if field % 3 == 0 else 190
    def width(line):
        line = re.sub(r"\{\d+\}", "MMMMMM", line)
        return sum(widths.get(c, 16) for c in line)

    spaced = text.replace(" ", "\u3000")
    lines = spaced.split("\n")
    if any(width(line) > limit for line in lines):
        lines = [""]
        for word in text.split():
            trial = lines[-1] + ("\u3000" if lines[-1] else "") + word
            if width(trial) <= limit:
                lines[-1] = trial
            else:
                lines.append(word)
    result = "\n".join(lines)
    assert all(width(line) <= limit for line in lines), (field, lines)
    assert len(lines) <= (1 if field % 3 == 0 else 3), (field, lines)
    assert result.split() == text.split() and len(result) == len(text)
    return result


def changes(root):
    font = (root / "lyt/3ds_font.arc").read_bytes()
    pos = font.index(b"CWDH") + 16
    widths = {chr(i + 32): font[pos + i * 3 + 1] + 1 for i in range(95)}
    for key, n in specs.items():
        name = "binary/" + key + ".bin"
        b = (root / name).read_bytes()
        orig = parse(b, n)
        assert encode(orig, n) == b
        t = json.loads((folder / (key + ".json")).read_text("utf8"))
        assert set(t) == {str(i) for i, (s, _) in enumerate(orig) if s}, key
        rows = orig.copy()
        for k, text in t.items():
            jp, meta = orig[int(k)]
            if key == "dream_mission":
                text = mission_layout(text, int(k), widths)
            value = checked_value(key, k, jp, text)
            rows[int(k)] = (value, meta)
        patched = encode(rows, n)
        assert parse(patched, n) == rows
        print(name, len(t), len(rows), len(b), len(patched))
        yield name, patched


if __name__ == "__main__":
    list(changes(Path("work/source")))
