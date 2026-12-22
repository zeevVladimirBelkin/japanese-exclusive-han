# SPDX-License-Identifier: MPL-2.0
"""Generate named corpus evidence independently of runtime coefficients."""
import argparse
import json
import math
from pathlib import Path
from collections import Counter

MIN_JAPANESE_COUNT = 20
RATIO_THRESHOLDS = (100, 50, 20, 10)

def evidence(v, totals):
    j = v["ja"]["count"]
    z = max(v[l]["count"] for l in ("zh_cn", "zh_tw"))
    lower = max(0, j-2*math.sqrt(j))*1e6/totals["ja"]
    upper = max((v[l]["count"]+3+2*math.sqrt(v[l]["count"]))*1e6/totals[l] for l in ("zh_cn","zh_tw"))
    ratio = lower/upper
    tags = []
    if j and not z:
        tags.append("japanese_observed_chinese_unobserved")
    if z:
        tags.append("chinese_corpus_observed")
    if j >= MIN_JAPANESE_COUNT:
        for threshold in RATIO_THRESHOLDS:
            if ratio >= threshold:
                tags.append("ja_enriched_"+str(threshold))
    return {"classifiers":tags, "conservative_ratio":round(ratio,6)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=Path("build/frequencies.json"))
    p.add_argument("--output",type=Path,default=Path("build/corpus-evidence.json"))
    a=p.parse_args()
    f=json.loads(a.input.read_text(encoding="utf8"))
    result={c:evidence(v,f["totals"]) for c,v in f["characters"].items()}
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print(dict(Counter(t for r in result.values() for t in r["classifiers"])))

if __name__=="__main__":
    main()
