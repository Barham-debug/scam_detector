"""Unit tests for the inference engine (independent of the scam knowledge)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine import combine_cf, Engine, KnowledgeBase  # noqa: E402


class TinyKB:
    """A minimal hand-written knowledge base to test the engine in isolation."""
    def __init__(self, rules, questions):
        self.rules, self.questions, self.goals = rules, questions, ["g"]
    def rules_for(self, c): return [r for r in self.rules if r["then"] == c]
    def is_askable(self, f): return f in self.questions


def answers(d):
    return lambda fact, q, why: d.get(fact, -1.0)


class TestCertaintyFactors(unittest.TestCase):
    def test_both_positive(self):
        self.assertAlmostEqual(combine_cf(0.8, 0.5), 0.9)
    def test_both_negative(self):
        self.assertAlmostEqual(combine_cf(-0.8, -0.5), -0.9)
    def test_conflicting_evidence_cancels(self):
        self.assertAlmostEqual(combine_cf(0.9, -0.9), 0.0)


class TestInference(unittest.TestCase):
    def test_and_uses_minimum(self):
        kb = TinyKB([{"id": "A", "if": ["a", "b"], "then": "g", "cf": 1.0}], {"a": "", "b": ""})
        self.assertAlmostEqual(Engine(kb, answers({"a": 1, "b": 0.6})).cf_of("g"), 0.6)

    def test_chaining_through_intermediate_fact(self):
        kb = TinyKB([{"id": "A", "if": ["a"], "then": "mid", "cf": 0.8},
                     {"id": "B", "if": ["mid"], "then": "g", "cf": 0.5}], {"a": ""})
        self.assertAlmostEqual(Engine(kb, answers({"a": 1})).cf_of("g"), 0.4)

    def test_short_circuit_avoids_needless_questions(self):
        kb = TinyKB([{"id": "A", "if": ["a", "b"], "then": "g", "cf": 1.0}], {"a": "", "b": ""})
        e = Engine(kb, answers({"a": -1}))
        e.cf_of("g")
        self.assertEqual(e.questions_asked, 1)

    def test_negated_condition(self):
        kb = TinyKB([{"id": "A", "if": ["not a"], "then": "g", "cf": 1.0}], {"a": ""})
        self.assertAlmostEqual(Engine(kb, answers({"a": -1})).cf_of("g"), 1.0)

    def test_each_question_asked_once(self):
        kb = TinyKB([{"id": "A", "if": ["a"], "then": "g", "cf": 0.5},
                     {"id": "B", "if": ["a"], "then": "g", "cf": 0.5}], {"a": ""})
        e = Engine(kb, answers({"a": 1}))
        e.cf_of("g")
        self.assertEqual(e.questions_asked, 1)

    def test_circular_rules_do_not_loop(self):
        kb = TinyKB([{"id": "A", "if": ["g"], "then": "g", "cf": 1.0}], {})
        self.assertEqual(Engine(kb, answers({})).cf_of("g"), 0.0)


class TestKnowledgeBase(unittest.TestCase):
    def test_every_condition_is_askable_or_derivable(self):
        for version in ("rules_v1.json", "rules_v2.json", "rules_v3.json", "rules_v4.json"):
            kb = KnowledgeBase(version)
            conclusions = {r["then"] for r in kb.rules}
            for r in kb.rules:
                for c in r["if"]:
                    fact = c.replace("not ", "")
                    self.assertTrue(fact in kb.questions or fact in conclusions,
                                    f"{version} {r['id']}: '{fact}' can never be established")

    def test_every_goal_has_a_frame_and_rule(self):
        kb = KnowledgeBase()
        for g in kb.goals:
            self.assertIn(g, kb.frames)
            self.assertTrue(kb.rules_for(g))

    def test_frame_inherits_generic_advice(self):
        frame = KnowledgeBase().frame("phishing_scam")
        self.assertTrue(any("159" in tip for tip in frame["advice"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
