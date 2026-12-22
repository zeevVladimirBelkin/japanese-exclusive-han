# SPDX-License-Identifier: MPL-2.0
"""Cross-reference Unihan with Kokuji Pinyin Data."""
import argparse
from collections import Counter
from pathlib import Path
import re
import xml.etree.ElementTree as ET
import zipfile
from generate import load, candidates, CHINESE, write_json

NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
POSITIVE = {"\u65e5\u672c\u81ea\u9020\u6c49\u5b57", "\u65e5\u672c\u7570\u4f53\u5b57", "\u65e5\u672c\u7565\u5b57", "\u65e5\u672c\u7565\u5b57\uff08\u65e5\u672c\u7b80\u4f53\u5b57\uff09"}
NEGATIVE = {"\u4e2d\u56fd\u53e4\u5b57\u6216\u4fd7\u5b57", "\u4e2d\u65e5\u540c\u5f62\u5b57"}

def read_rows(path):
    with zipfile.ZipFile(path) as z:
        strings = ["".join(t.text or "" for t in si.findall(".//s:t", NS))
                   for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        for row in sheet.findall(".//s:row", NS):
            cells = {}
            for cell in row:
                v = cell.find("s:v", NS)
                if v is not None and v.text is not None:
                    cells[re.match(r"[A-Z]+", cell.get("r")).group()] = strings[int(v.text)] if cell.get("t") == "s" else v.text
            yield cells

def classify(row):
    category = row.get("H", "").strip()
    if category in NEGATIVE:
        return "exclude"
    if category in POSITIVE:
        return "review"
    return "uncertain"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--workbook", type=Path, required=True)
    p.add_argument("--output", type=Path, default=Path("build/kokuji-crosscheck.json"))
    a = p.parse_args()
    records = load(a.archive)
    queue = candidates(records)
    result = []
    categories = Counter()
    for row in read_rows(a.workbook):
        match = re.fullmatch(r"(.+) U\+([0-9A-Fa-f]{4,6})", row.get("B", "").strip())
        if not match:
            continue
        cp = "U+" + match[2].upper()
        if match[1] != chr(int(match[2],16)):
            continue
        fields = records.get(cp, {})
        decision = classify(row)
        categories[row.get("H","")] += 1
        result.append({"codepoint":cp, "character":match[1], "source_row":row.get("A"), "category":row.get("H",""), "decision":decision, "unihan_candidate":cp in queue, "chinese_fields":sorted(CHINESE.intersection(fields)), "dictionary_named":bool(row.get("K","").strip()), "variant_fields":sorted(k for k in fields if "Variant" in k)})
    a.output.parent.mkdir(parents=True, exist_ok=True)
    write_json(a.output, result)
    print("Rows:",len(result),"Decisions:",dict(Counter(r["decision"] for r in result)))
    print("Categories:",ascii(dict(categories)))
    print("Positive without Chinese fields:",sum(r["decision"]=="review" and not r["chinese_fields"] for r in result))
    print("Positive overlapping Unihan candidates:",sum(r["decision"]=="review" and r["unihan_candidate"] for r in result))

if __name__ == "__main__":
    main()
