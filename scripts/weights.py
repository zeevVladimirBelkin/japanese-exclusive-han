# SPDX-License-Identifier: MPL-2.0
"""Compile a sparse runtime weight map from named categories."""
import argparse
import json
from pathlib import Path

def compile_weights(rows, coefficients):
    for name, value in coefficients.items():
        if type(value) not in (int, float) or not 0 <= value <= 1:
            raise ValueError("Invalid coefficient: " + name)
    result = {}
    seen = set()
    for row in rows:
        char = row["character"]
        if len(char) != 1 or char in seen:
            raise ValueError("Invalid or duplicate character")
        seen.add(char)
        weight = coefficients[row["weight_category"]]
        if weight != 1:
            result[char] = weight
    return result

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=Path("build/classified.json"))
    p.add_argument("--coefficients", type=Path, default=Path("weights.json"))
    p.add_argument("--output", type=Path, default=Path("build/chinese-weights.json"))
    a = p.parse_args()
    result = compile_weights(json.loads(a.input.read_text(encoding="utf8")), json.loads(a.coefficients.read_text(encoding="utf8")))
    a.output.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":"))+"\n", encoding="utf8")
    print("Non-default weights:", len(result))

if __name__ == "__main__":
    main()
