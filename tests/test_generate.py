# SPDX-License-Identifier: MPL-2.0
import unittest
from scripts.generate import candidates, reviewed

class GeneratorTests(unittest.TestCase):
    def test_candidate_filter(self):
        j = {"kIRG_JSource":"J", "kJapanese":"x"}
        self.assertEqual(set(candidates({"U+20000":j, "U+20001":dict(j,kMandarin="x"), "U+20002":{}})), {"U+20000"})
    def test_no_automatic_acceptance(self):
        self.assertEqual(reviewed({"U+20000":{"kIRG_JSource":"J"}}, {}), [])
    def test_missing_evidence(self):
        with self.assertRaises(ValueError):
            reviewed({"U+20000":{"kIRG_JSource":"J"}}, {"U+20000":{"decision":"include"}})
    def test_chinese_evidence(self):
        r={"decision":"include","japanese_evidence":"source","chinese_check":"source","rationale":"reason"}
        with self.assertRaises(ValueError):
            reviewed({"U+20000":{"kIRG_JSource":"J","kMandarin":"x"}}, {"U+20000":r})
        r["chinese_fields_explanation"]="reviewed"
        self.assertEqual(reviewed({"U+20000":{"kIRG_JSource":"J","kMandarin":"x"}}, {"U+20000":r})[0]["character"], chr(0x20000))
