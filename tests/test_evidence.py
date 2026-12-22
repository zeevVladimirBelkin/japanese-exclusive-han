# SPDX-License-Identifier: MPL-2.0
import unittest
from scripts.components import select, decomposer
from scripts.corpus_evidence import evidence

class EvidenceTests(unittest.TestCase):
    def test_locale(self):
        self.assertEqual(select(["a[G]", "b[J]", "c"], "J"), "b")
        self.assertEqual(select(["a[G]", "c"], "J"), "c")
        self.assertIsNone(select(["a[G]"], "J"))
    def test_cycle(self):
        self.assertEqual(decomposer({"a":["b"],"b":["a"]},"J",True)("a"),{"a"})
    def test_entity(self):
        self.assertEqual(decomposer({"a":["\u2ff0&CDP-1234;b"]},"J",False)("a"),{"&CDP-1234;","b"})
    def test_frequency(self):
        totals=dict.fromkeys(("ja","zh_cn","zh_tw"),1000000)
        v={"ja":{"count":1000},"zh_cn":{"count":0},"zh_tw":{"count":0}}
        self.assertIn("ja_enriched_100",evidence(v,totals)["classifiers"])
        v["zh_tw"]["count"]=1000
        self.assertNotIn("ja_enriched_10",evidence(v,totals)["classifiers"])
    def test_small_sample(self):
        totals=dict.fromkeys(("ja","zh_cn","zh_tw"),1000000)
        v={"ja":{"count":1},"zh_cn":{"count":0},"zh_tw":{"count":0}}
        self.assertEqual(evidence(v,totals)["classifiers"],["japanese_observed_chinese_unobserved"])
