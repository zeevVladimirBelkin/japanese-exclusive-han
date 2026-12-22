# SPDX-License-Identifier: MPL-2.0
"""Build a categorical evidence table; do not infer attested usage from readings."""
import argparse
import json
from pathlib import Path
from collections import Counter
try:
    from .generate import load, write_json
except ImportError:
    from generate import load, write_json

VIRTUAL_INDEX_FIELDS = {"kKangXi", "kIRGKangXi", "kHanYu", "kIRGHanyuDaZidian"}
REGISTRATION_FIELDS = {"kIRG_GSource", "kIRG_HSource", "kIRG_TSource", "kIRG_MSource", "kIRG_SSource"}

def virtual_indices(fields):
    return {k for k in VIRTUAL_INDEX_FIELDS if fields.get(k)
            and all(v[-1] in "123" for v in fields[k].split())}

def classify(row, fields):
    tags = []
    if row["decision"] == "exclude":
        tags.append("chinese_or_shared_form")
    elif row["decision"] == "review":
        tags.append("japanese_form")
    else:
        tags.append("origin_uncertain")
    if row["unihan_candidate"]:
        tags.append("no_chinese_fields")
    if row["chinese_fields"]:
        tags.append("chinese_metadata")
    if any(k in fields for k in ("kMandarin", "kCantonese")):
        tags.append("chinese_reading_present")
    if row["dictionary_named"]:
        tags.append("dictionary_reference")
    if row["variant_fields"]:
        tags.append("variant_relationship")
    virtual = virtual_indices(fields)
    remaining = set(row["chinese_fields"]) - virtual
    if virtual:
        tags.append("virtual_dictionary_index")
    if remaining & VIRTUAL_INDEX_FIELDS:
        tags.append("nonvirtual_dictionary_index")
    if remaining & REGISTRATION_FIELDS:
        tags.append("irg_registration")
    if row["decision"] == "exclude":
        category = "shared_or_chinese"
    elif row["decision"] == "review" and row["unihan_candidate"] and not row["dictionary_named"] and not row["variant_fields"]:
        category = "strong_japanese_candidate"
    elif (row["decision"] == "review" and virtual and not remaining
          and not row["dictionary_named"] and not row["variant_fields"]):
        category = "strong_japanese_candidate"
    else:
        category = "unresolved"
    return {**row, "classifiers": tags, "weight_category": category,
            "review_status": "provisional", "virtual_index_fields": sorted(virtual),
            "remaining_chinese_fields": sorted(remaining)}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, required=True)
    p.add_argument("--crosscheck", type=Path, default=Path("build/kokuji-crosscheck.json"))
    p.add_argument("--output", type=Path, default=Path("build/classified.json"))
    a = p.parse_args()
    records = load(a.archive)
    rows = json.loads(a.crosscheck.read_text(encoding="utf8"))
    result = [classify(r, records.get(r["codepoint"], {})) for r in rows]
    write_json(a.output, result)
    print(dict(Counter(r["weight_category"] for r in result)))

if __name__ == "__main__":
    main()
