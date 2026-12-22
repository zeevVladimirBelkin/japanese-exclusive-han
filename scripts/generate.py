# SPDX-License-Identifier: MPL-2.0
"""Generate a conservative candidate queue and a separately reviewed dataset."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import urllib.request
import zipfile

VERSION = "17.0.0"
URL = f"https://www.unicode.org/Public/{VERSION}/ucd/Unihan.zip"
JAPANESE = {"kJapanese", "kJapaneseKun", "kJapaneseOn"}
CHINESE = set("""kIRG_GSource kIRG_HSource kIRG_TSource kIRG_MSource kIRG_SSource
kMandarin kCantonese kHanyuPinlu kHanyuPinyin kFanqie kTang kSMSZD2003Readings
kTGHZ2013 kXHC1983 kZhuang kCihaiT kHanYu kIRGHanyuDaZidian kKangXi
kIRGKangXi kGSR kSBGY kSMSZD2003Index kBigFive kCCCII kCNS1986 kCNS1992
kGB0 kGB1 kGB3 kGB5 kGB8 kPseudoGB1 kTGH kMainlandTelegraph kTaiwanTelegraph
kCheungBauer kCheungBauerIndex kCowles kFenn kFennIndex kKarlgren kLau
kMatthews kMeyerWempe kHKGlyph""".split())

def load(path):
    records = collections.defaultdict(dict)
    with zipfile.ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            if not name.startswith("Unihan_") or not name.endswith(".txt"):
                continue
            for line in archive.read(name).decode("utf-8").splitlines():
                if line.startswith("U+"):
                    cp, field, value = line.split("\t", 2)
                    records[cp][field] = value
    return records

def candidates(records):
    return {cp: fields for cp, fields in sorted(records.items(), key=lambda x: int(x[0][2:],16))
            if "kIRG_JSource" in fields and JAPANESE.intersection(fields)
            and not CHINESE.intersection(fields)}

def reviewed(records, reviews):
    result = []
    for cp, review in sorted(reviews.items(), key=lambda x: int(x[0][2:],16)):
        if review.get("decision") != "include":
            continue
        fields = records.get(cp, {})
        if "kIRG_JSource" not in fields:
            raise ValueError(f"{cp}: missing Japanese source")
        for key in ("japanese_evidence", "chinese_check", "rationale"):
            if not isinstance(review.get(key), str) or not review[key].strip():
                raise ValueError(f"{cp}: missing {key}")
        if CHINESE.intersection(fields) and not review.get("chinese_fields_explanation", "").strip():
            raise ValueError(f"{cp}: unresolved Chinese evidence")
        result.append({"codepoint": cp, "character": chr(int(cp[2:],16)), **review})
    return result

def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=Path(".cache/Unihan.zip"))
    parser.add_argument("--reviews", type=Path, default=Path("reviews.json"))
    parser.add_argument("--output", type=Path, default=Path("build"))
    args = parser.parse_args()
    if not args.archive.exists():
        args.archive.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(URL, args.archive)
    records = load(args.archive)
    queue = candidates(records)
    reviews = json.loads(args.reviews.read_text(encoding="utf-8"))
    accepted = reviewed(records, reviews)
    args.output.mkdir(parents=True, exist_ok=True)
    write_json(args.output/"candidates.json", [{"codepoint": cp, "character": chr(int(cp[2:],16)), "unihan": fields} for cp, fields in queue.items()])
    write_json(args.output/"japanese-exclusive-han.json", accepted)
    (args.output/"japanese-exclusive-han.txt").write_text("".join(x["character"] for x in accepted)+"\n", encoding="utf-8")
    write_json(args.output/"manifest.json", {"unihan_version": VERSION, "archive_sha256": hashlib.sha256(args.archive.read_bytes()).hexdigest(), "candidate_count": len(queue), "accepted_count": len(accepted)})
    print(f"{len(queue)} candidates; {len(accepted)} reviewed entries")

if __name__ == "__main__":
    main()
