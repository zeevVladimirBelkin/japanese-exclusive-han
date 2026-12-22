# SPDX-License-Identifier: MPL-2.0
import unittest
from scripts.classify import classify
from scripts.weights import compile_weights

class WeightTests(unittest.TestCase):
    def test_reading_is_not_proof(self):
        row = dict(decision="review", unihan_candidate=False, chinese_fields=["kMandarin"], dictionary_named=False, variant_fields=[])
        result = classify(row, {"kMandarin":"x"})
        self.assertEqual(result["weight_category"], "unresolved")
        self.assertIn("chinese_reading_present", result["classifiers"])
    def test_virtual_indices(self):
        from scripts.classify import virtual_indices
        self.assertEqual(virtual_indices({"kKangXi":"0311.061", "kHanYu":"10770.081 10770.080", "kIRGHanyuDaZidian":"10770.081"}), {"kKangXi","kIRGHanyuDaZidian"})
    def test_virtual_only_candidate(self):
        row = dict(decision="review", unihan_candidate=False, chinese_fields=["kKangXi"], dictionary_named=False, variant_fields=[])
        self.assertEqual(classify(row, {"kKangXi":"0311.061"})["weight_category"], "strong_japanese_candidate")
        self.assertEqual(classify(row, {"kKangXi":"0311.060"})["weight_category"], "unresolved")
    def test_sparse(self):
        self.assertEqual(compile_weights([dict(character="a",weight_category="x"),dict(character="b",weight_category="y")],{"x":0.2,"y":1}),{"a":0.2})
    def test_invalid_weight(self):
        with self.assertRaises(ValueError):
            compile_weights([],{"x":2})
