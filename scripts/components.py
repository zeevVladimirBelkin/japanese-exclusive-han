# SPDX-License-Identifier: MPL-2.0
"""Local IDS component statistics with locale selection and cycle protection."""
import argparse
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import re

LOCALES = {"ja":"J", "zh_cn":"G", "zh_tw":"T"}
TOKEN = re.compile(r"&[^;]+;|.")
TAG = re.compile(r"\[([^]]+)\]")

def read_ids(path):
    result = {}
    for line in path.read_text(encoding="utf8").splitlines():
        if line.startswith("U+"):
            a=line.split("\t")
            if len(a)>=3:
                result[a[1]]=a[2:]
    return result

def select(options, locale):
    specific = [s for s in options if any(locale in t for t in TAG.findall(s))]
    generic = [s for s in options if not TAG.search(s)]
    choices = specific or generic
    if not choices:
        return None
    return TAG.sub("",choices[0])

def decomposer(ids, locale, recursive):
    def walk(c, seen):
        if c in seen:
            return {c}
        seq=select(ids.get(c,[]),locale)
        if not seq or seq==c:
            return {c}
        parts={p for p in TOKEN.findall(seq) if not (len(p)==1 and 0x2ff0<=ord(p)<=0x2fff)}
        if not recursive:
            return parts
        return set().union(*(walk(p,seen|{c}) for p in parts))
    return lru_cache(maxsize=None)(lambda c: walk(c,set()))

def analyze(f, ids, recursive):
    counts={l:Counter() for l in LOCALES}
    covered=Counter()
    for l,locale in LOCALES.items():
        decompose=decomposer(ids,locale,recursive)
        for c,v in f["characters"].items():
            n=v[l]["count"]
            if not n or select(ids.get(c,[]),locale) is None:
                continue
            covered[l]+=n
            for part in decompose(c):
                counts[l][part]+=n
    return {"covered":dict(covered),"components":{c:{l:round(counts[l][c]*1e6/covered[l],6) for l in LOCALES} for c in sorted(set().union(*counts.values()))}}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ids",type=Path,default=Path(".cache/ids.txt"))
    p.add_argument("--frequencies",type=Path,default=Path("build/frequencies.json"))
    p.add_argument("--output",type=Path,default=Path("build/component-frequencies.json"))
    p.add_argument("--recursive",action="store_true")
    a=p.parse_args()
    result=analyze(json.loads(a.frequencies.read_text(encoding="utf8")),read_ids(a.ids),a.recursive)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print("Components:",len(result["components"]),"Covered:",result["covered"])

if __name__=="__main__":
    main()
