import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "ad-angle-mill" / "scripts"))
import angles


PAGE = " ".join([
    "The kettle boils in 90 seconds.",
    "The body is stainless steel.",
    "The handle stays cool.",
    "The base uses 1500 watts.",
    "The lid opens with one hand.",
    "The cord stores under the base.",
    "The spout pours without dripping.",
    "The steel resists fingerprints.",
    "The light shows when the water is hot.",
    "The warranty covers 2 years.",
])
SENTENCES = [part.strip() for part in PAGE.split(".") if part.strip()]


def angle(index):
    sentence = SENTENCES[index] + "."
    return {
        "hook": f"Still putting up with kettle habit {'abcdefghij'[index]}?",
        "proof": sentence,
        "objection": "It feels like one more appliance.",
        "primary": sentence,
        "claims": [sentence],
    }


def packet(items=None, **overrides):
    body = {"page": PAGE, "visible_limit": 125, "angles": items or [angle(i) for i in range(10)]}
    body.update(overrides)
    return body


class AngleTests(unittest.TestCase):
    def test_ten_sourced_angles_pass(self):
        result = angles.check(packet())
        self.assertTrue(result["pass"], result["violations"])
        self.assertEqual(len(result["angles"]), 10)
        self.assertTrue(all(item["primary_chars"] <= 125 for item in result["angles"]))
        example = ROOT / "skills" / "ad-angle-mill" / "examples" / "angles.json"
        self.assertTrue(angles.check(json.loads(example.read_text(encoding="utf-8")))["pass"])

    def test_nine_angles_fail(self):
        result = angles.check(packet([angle(i) for i in range(9)]))
        self.assertFalse(result["pass"])
        self.assertIn("expected 10 angles", result["violations"])

    def test_claim_off_the_page_fails(self):
        items = [angle(i) for i in range(10)]
        items[3]["claims"] = ["The kettle boils in 30 seconds."]
        result = angles.check(packet(items))
        self.assertFalse(result["pass"])
        self.assertTrue(any("claim is not a sentence from the page" in reason for reason in result["rejected"][0]["reasons"]))

    def test_proof_must_be_a_page_sentence(self):
        items = [angle(i) for i in range(10)]
        items[0]["proof"] = "People love this kettle."
        result = angles.check(packet(items))
        self.assertIn("proof is not a sentence from the page", result["rejected"][0]["reasons"])

    def test_primary_over_the_visible_limit_fails(self):
        items = [angle(i) for i in range(10)]
        items[1]["primary"] = "x" * 126
        result = angles.check(packet(items))
        self.assertIn("primary is over the visible limit", result["rejected"][0]["reasons"])

    def test_invented_number_fails(self):
        items = [angle(i) for i in range(10)]
        items[2]["hook"] = "Boils in 12 seconds?"
        result = angles.check(packet(items))
        self.assertIn("ad adds a number that is not on the page", result["rejected"][0]["reasons"])

    def test_best_is_blocked_when_the_page_does_not_say_it(self):
        items = [angle(i) for i in range(10)]
        items[4]["hook"] = "The best kettle on the counter?"
        result = angles.check(packet(items))
        self.assertIn("ad adds a promise that is not on the page", result["rejected"][0]["reasons"])

    def test_cli_usage(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(angles.main([]), 2)


if __name__ == "__main__":
    unittest.main()
