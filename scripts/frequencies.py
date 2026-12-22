# SPDX-License-Identifier: MPL-2.0
"""Compare Han character frequencies from weighted token lists."""
import argparse
from collections import Counter
import json
from pathlib import Path
import unicodedata

LANGUAGES = ("ja", "zh_cn", "zh_tw")

def is_han(c):
    return unicodedata.name(c, "").startswith(("CJK UNIFIED IDEOGRAPH-", "CJK COMPATIBILITY IDEOGRAPH-")) or c == "\u3007"

def count_chars(path):
    counts = Counter()
    with path.open(encoding="utf-8-sig") as f:
        for line in f:
            token, count = line.rstrip().rsplit(maxsplit=1)
            n = int(count)
            if n < 0:
                raise ValueError("Negative count")
            for c in token:
                if is_han(c):
                    counts[c] += n
    return counts

def compare(counts):
    totals = {lang: sum(c.values()) for lang,c in counts.items()}
    chars = set().union(*(c.keys() for c in counts.values()))
    result = {}
    for c in sorted(chars):
        result[c] = {lang: {"count": counts[lang][c], "ppm": round(counts[lang][c]*1e6/totals[lang], 6)} for lang in counts}
    return totals, result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory", type=Path, default=Path(".cache/frequencies"))
    p.add_argument("--output", type=Path, default=Path("build/frequencies.json"))
    p.add_argument("--classified", type=Path, default=Path("build/classified.json"))
    a = p.parse_args()
    counts = {lang: count_chars(a.directory/(lang+".txt")) for lang in LANGUAGES}
    totals, result = compare(counts)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps({"totals":totals,"characters":result},ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    if a.classified.exists():
        rows = json.loads(a.classified.read_text(encoding="utf8"))
        merged = [{**r, "frequency": result.get(r["character"])} for r in rows]
        a.output.with_name("classified-frequencies.json").write_text(json.dumps(merged, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    print("Han totals:",totals,"Unique:",len(result))
    print("Japanese observed, Chinese unobserved:",sum(v["ja"]["count"]>0 and not v["zh_cn"]["count"] and not v["zh_tw"]["count"] for v in result.values()))

if __name__ == "__main__":
    main()
