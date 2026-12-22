# SPDX-License-Identifier: MPL-2.0
import json,itertools,math
from pathlib import Path
from collections import Counter
from frequencies import is_han
B=Path("build")
ROOT=Path(".cache/calibration/flores200_dataset")
rows={r["character"]:r for r in json.loads((B/"combined-evidence.json").read_text(encoding="utf8"))}
langs=("jpn_Jpan","zho_Hans","zho_Hant")
def samples(split):
    out=[]
    for lang in langs:
        for line in (ROOT/split/(lang+"."+split)).read_text(encoding="utf8").splitlines():
            run=""
            for c in line+" ":
                if is_han(c): run+=c
                elif run:
                    # Nonoverlapping chunks of at most four, preserving natural boundaries.
                    for i in range(0,len(run),4):
                        out.append((lang,run[i:i+4]))
                    run=""
    return out
def features(s):
    a=Counter()
    for c in s:
        r=rows.get(c,{})
        cat=r.get("proposed_category","unresolved")
        if cat.startswith("corpus_"): a[cat]+=1
        elif r.get("orthographic_category")=="strong_japanese_candidate": a["strong"]+=1
        elif cat!="shared_or_chinese" and r.get("japanese_enriched_components"): a["component"]+=1
    return a,len(s)
keys=("corpus_ja_enriched_100","corpus_ja_enriched_50","corpus_ja_enriched_20","corpus_ja_enriched_10","strong","component")
def prepare(split):
    return [(l,*features(s)) for l,s in samples(split)]
def evaluate(data,w,threshold):
    counts=Counter()
    for l,a,n in data:
        score=sum(a[k]*(1-v) for k,v in zip(keys,w))/n
        pred=score>=threshold
        counts[l,"total"]+=1
        counts[l,"ja"]+=pred
    recall=counts[langs[0],"ja"]/counts[langs[0],"total"]
    fpr=max(counts[l,"ja"]/counts[l,"total"] for l in langs[1:])
    return recall,fpr,counts
def main():
    dev=prepare("dev"); test=prepare("devtest")
    print("Samples",Counter(l for l,_,_ in dev),Counter(l for l,_,_ in test))
    results={}
    for mode,options in [
        ("orthographic",[(1,1,1,1,.1,1)]),
        ("corpus",[(a,b,c,d,.1,1) for a,b,c,d in [(0.02,.05,.1,.2),(.05,.1,.2,.5),(.1,.2,.4,.7),(0,0,0,0)]]),
        ("components",[(a,b,c,d,.1,e) for a,b,c,d in [(0.02,.05,.1,.2),(.05,.1,.2,.5),(.1,.2,.4,.7),(0,0,0,0)] for e in (.5,.75,.9,1)])]:
        best=None
        for w in options:
            for threshold in (.05,.1,.15,.2,.25,.3,.4,.5,.6,.75,.9):
                recall,fpr,_=evaluate(dev,w,threshold)
                rank=(fpr<=.01,recall if fpr<=.01 else -fpr,-fpr,threshold)
                if best is None or rank>best[0]: best=(rank,w,threshold)
        _,w,threshold=best
        report={}
        for split,data in [("dev",dev),("devtest",test)]:
            recall,fpr,counts=evaluate(data,w,threshold)
            report[split]={"recall":recall,"max_fpr":fpr,"counts":{l:{"total":counts[l,"total"],"ja":counts[l,"ja"]} for l in langs}}
        results[mode]={"weights":dict(zip(keys,w)),"threshold":threshold,**report}
    (B/"calibration.json").write_text(json.dumps(results,indent=2),encoding="utf8")
    print(json.dumps(results,indent=2))
if __name__=="__main__": main()
