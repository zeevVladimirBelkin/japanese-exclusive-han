# SPDX-License-Identifier: MPL-2.0
"""Merge local orthographic, corpus and component evidence."""
import json
from pathlib import Path
from collections import Counter
from components import read_ids, decomposer

def main():
    b=Path("build")
    rows=json.loads((b/"classified.json").read_text(encoding="utf8"))
    corpus=json.loads((b/"corpus-evidence.json").read_text(encoding="utf8"))
    freq=json.loads((b/"component-frequencies.json").read_text(encoding="utf8"))["components"]
    ids=read_ids(Path(".cache/ids.txt"))
    split=decomposer(ids,"J",False)
    orth={r["character"]:r for r in rows}
    result=[]
    for c in sorted(orth.keys()|corpus.keys()):
        r=orth.get(c,{})
        e=corpus.get(c,{})
        parts=[]
        for p in sorted(split(c)-{c}):
            v=freq.get(p)
            if v and v["ja"]>=100 and v["ja"]>=20*max(v["zh_cn"],v["zh_tw"],1):
                parts.append(p)
        tags=e.get("classifiers",[])
        category=r.get("weight_category","unresolved")
        if category not in ("shared_or_chinese","verified_exclusive"):
            if "ja_enriched_100" in tags:
                category="corpus_ja_enriched_100"
            elif "ja_enriched_50" in tags:
                category="corpus_ja_enriched_50"
            elif "ja_enriched_20" in tags:
                category="corpus_ja_enriched_20"
            elif "ja_enriched_10" in tags:
                category="corpus_ja_enriched_10"
        result.append({"character":c,"orthographic_classifiers":r.get("classifiers",[]),"orthographic_category":r.get("weight_category"),"corpus_classifiers":tags,"conservative_ratio":e.get("conservative_ratio"),"japanese_enriched_components":parts,"proposed_category":category})
    (b/"combined-evidence.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print("Total:",len(result))
    print(dict(Counter(r["proposed_category"] for r in result)))
    print("Component evidence:",sum(bool(r["japanese_enriched_components"]) for r in result))
    print("Component evidence without corpus enrichment:",sum(bool(r["japanese_enriched_components"]) and not any(t.startswith("ja_enriched_") for t in r["corpus_classifiers"]) for r in result))
if __name__=="__main__":
    main()
