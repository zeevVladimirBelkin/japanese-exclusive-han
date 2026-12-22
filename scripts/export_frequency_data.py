# SPDX-License-Identifier: MPL-2.0
"""Export frequency-only data; no dictionary or IDS inputs."""
import json
import shutil
from pathlib import Path
from collections import Counter
from frequencies import is_han

def main():
    b=Path("build")
    d=Path("data")
    d.mkdir(exist_ok=True)
    evidence=json.loads((b/"corpus-evidence.json").read_text(encoding="utf8"))
    weights={}
    for ch,r in evidence.items():
        for t,v in [(100,.02),(50,.05),(20,.1),(10,.2)]:
            if "ja_enriched_"+str(t) in r["classifiers"]:
                weights[ch]=v
                break
    report={}
    root=Path(".cache/calibration/flores200_dataset")
    for split in ("dev","devtest"):
        report[split]={}
        for lang in ("jpn_Jpan","zho_Hans","zho_Hant"):
            counts=Counter(total=0,ja=0)
            for line in (root/split/(lang+"."+split)).read_text(encoding="utf8").splitlines():
                run=""
                for ch in line+" ":
                    if is_han(ch):
                        run+=ch
                    elif run:
                        for i in range(0,len(run),4):
                            chunk=run[i:i+4]
                            counts["total"]+=1
                            counts["ja"]+=sum(1-weights.get(c,1) for c in chunk)/len(chunk)>=.3
                        run=""
            report[split][lang]=dict(counts)
    (d/"chinese-weights.json").write_text(json.dumps(weights,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf8")
    shutil.copyfile(b/"frequencies.json",d/"character-frequencies.json")
    (d/"calibration.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf8")
    print(len(weights),report)
if __name__=="__main__":
    main()
