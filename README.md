# japanese-exclusive-han

High-precision research dataset for distinguishing Japanese from Chinese Han text. Absence of Chinese readings is not proof of exclusivity.

## Generate

Run `python scripts/generate.py` from the repository root (Python 3.9+). Use `--archive PATH` for an existing Unihan 17.0.0 ZIP. Outputs are written to `build/`.

The candidate queue requires Japanese source and reading evidence and excludes known Chinese source, reading and dictionary fields. It is not a verified dataset. `reviews.json` records independent review decisions keyed by Unicode codepoint (e.g. `U+1234`). An include decision requires `japanese_evidence`, `chinese_check`, and `rationale` strings, and `chinese_fields_explanation` if Unihan contains Chinese evidence. Reviewers must cite actual sources and distinguish assigned Chinese readings from independent Chinese usage. Variant relationships require manual review. No absolute guarantee of absence in all historical texts is claimed.

The generator is MPL-2.0. Dataset licensing is pending source-rights review; generated candidates are not a public release. See THIRD_PARTY_NOTICES.md.

## Cross-check

Clone https://github.com/21d4e/kokuji-pinyin-data into `.cache/kokuji-pinyin-data` and check out `9148d3e6e6ba3d5b7a9ce3354bf937c89d76269c`. Run `python scripts/crosscheck.py --archive PATH --workbook PATH` with the XLSX in its `res/` directory. The output is a review queue, not an accepted dataset.

## Categorical evidence and weights

After cross-checking, run `python scripts/classify.py --archive PATH` and `python scripts/weights.py`. The first creates `build/classified.json` with multiple evidence classifiers, a named weight category and provisional review status. The second compiles `build/chinese-weights.json` using `weights.json`; missing characters have weight 1. Coefficients are heuristic and independently configurable. Chinese readings alone do not establish independent Chinese usage or prove that a reading was artificially assigned. Categories requiring such evidence remain unresolved until investigated. The strict reviewed dataset remains separate.
