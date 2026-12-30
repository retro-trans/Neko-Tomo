"""Generate offline review candidates. Never edits build input."""

import json, re, sys, collections
from pathlib import Path
import os

if "--gpu" in sys.argv:
    import nvidia.cublas

    os.environ["PATH"] = (
        str(Path(nvidia.cublas.__path__[0]) / "bin") + os.pathsep + os.environ["PATH"]
    )
import ctranslate2 as ct, sentencepiece as sp

model = Path("work/model")
src = sp.SentencePieceProcessor(model_file=str(model / "spm.ja.nopretok.model"))
tgt = sp.SentencePieceProcessor(model_file=str(model / "spm.en.nopretok.model"))
engine = ct.Translator(
    str(model),
    device="cuda" if "--gpu" in sys.argv else "cpu",
    compute_type="int8_float16" if "--gpu" in sys.argv else "int8",
    intra_threads=4,
)


def translate(batch):
    inputs = [src.encode(s, out_type=str) for s in batch]
    results = engine.translate_batch(
        inputs, beam_size=3, max_decoding_length=96, repetition_penalty=1.08
    )
    return [tgt.decode(r.hypotheses[0]) for r in results]


if __name__ == "__main__":
    lines = collections.Counter()
    for line in Path("work/source/index.jsonl").open(encoding="utf8"):
        d = json.loads(line)
        if not d["en"]:
            s = (
                re.sub(r"\{636f6c31.*?\}", "", d["jp"])
                .replace("\n", "")
                .replace("　", " ")
            )
            s = re.sub(
                r"\{[^}]+\}",
                lambda m: dict(
                    rept00="アリス", rept03="ミケ", rept04="トム", reptba="ありがとう"
                ).get(m[0][1:-1], "リン"),
                s,
            )
            if s:
                lines[s] += 1
    output = Path("work/source/candidates.en.jsonl")
    done = (
        {json.loads(row)[0] for row in output.open(encoding="utf8")}
        if output.exists()
        else set()
    )
    todo = [s for s, n in lines.most_common() if s not in done]
    print(len(todo), list(zip(todo, translate(todo[:8])))[:8], flush=True)
    if "--write" in sys.argv:
        with output.open("a", encoding="utf8") as f:
            for i in range(0, len(todo), 64):
                batch = todo[i : i + 64]
                for pair in zip(batch, translate(batch)):
                    f.write(json.dumps(pair, ensure_ascii=False) + "\n")
                f.flush()
                if i % 1024 == 0:
                    print(i, flush=True)
