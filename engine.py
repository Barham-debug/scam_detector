"""
Inference engine for the Scam Detector expert system.

Knowledge representation
  * Production rules (IF conditions THEN conclusion WITH certainty factor),
    loaded from knowledge/rules_vX.json.
  * Frames describing each scam type (knowledge/scam_frames.json), with
    slot inheritance through an 'is_a' link.

Inference
  * Goal-driven BACKWARD CHAINING. For each hypothesis (scam type), the engine
    finds rules that conclude it and tries to prove their conditions; this
    recurses depth-first until it reaches facts that can only be asked of the
    user.
  * Uncertainty is handled with MYCIN-style certainty factors (CF, -1..+1).
  * An explanation facility answers WHY (why is a question being asked?) and
    HOW (how was a conclusion reached?).

The engine knows nothing about scams: all domain knowledge lives in the JSON
files. This separation of knowledge base and inference engine is the defining
feature of an expert-system shell.
"""

import json
from pathlib import Path

KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"

THRESHOLD = 0.2      # a premise must reach this CF for a rule to fire
DETECTED = 0.5       # conclusions at or above this CF are reported as likely


def combine_cf(a, b):
    """Combine two CFs for the same conclusion (MYCIN combination function)."""
    if a >= 0 and b >= 0:
        return a + b * (1 - a)
    if a < 0 and b < 0:
        return a + b * (1 + a)
    return (a + b) / (1 - min(abs(a), abs(b)))


class KnowledgeBase:
    def __init__(self, rules_file="rules_v4.json"):
        rules_data = json.loads((KNOWLEDGE_DIR / rules_file).read_text())
        self.version = rules_data["version"]
        self.goals = rules_data["goals"]
        self.rules = rules_data["rules"]
        self.questions = json.loads((KNOWLEDGE_DIR / "questions.json").read_text())
        self.frames = json.loads((KNOWLEDGE_DIR / "scam_frames.json").read_text())

    def rules_for(self, conclusion):
        return [r for r in self.rules if r["then"] == conclusion]

    def is_askable(self, fact):
        return fact in self.questions

    def frame(self, name):
        """Return a frame with inherited slots filled in from its parent."""
        own = self.frames[name]
        if "is_a" not in own:
            return dict(own)
        parent = self.frame(own["is_a"])
        merged = {**parent, **own}
        merged["advice"] = own.get("advice", []) + parent.get("advice", [])
        return merged


class Engine:
    """Backward-chaining engine with certainty factors and explanations.

    ask_fn(fact, question, why_stack) -> CF in [-1, 1]
        Called when an askable fact is needed. why_stack is the list of rules
        currently being tried (innermost last), used to answer WHY.
    """

    def __init__(self, kb, ask_fn):
        self.kb = kb
        self.ask_fn = ask_fn
        self.known = {}        # fact -> CF (working memory)
        self.how = {}          # fact -> list of (rule_id, contribution)
        self.why_stack = []    # rules currently under evaluation
        self.in_progress = set()
        self.questions_asked = 0

    # ---- core ------------------------------------------------------------
    def cf_of(self, fact):
        if fact in self.known:
            return self.known[fact]
        if fact in self.in_progress:        # guard against circular rules
            return 0.0
        self.in_progress.add(fact)

        rules = self.kb.rules_for(fact)
        if rules:
            cf = None
            for rule in rules:
                contribution = self._fire(rule)
                if contribution is not None:
                    cf = contribution if cf is None else combine_cf(cf, contribution)
            cf = 0.0 if cf is None else cf
        elif self.kb.is_askable(fact):
            cf = self.ask_fn(fact, self.kb.questions[fact], list(self.why_stack))
            self.questions_asked += 1
        else:
            cf = 0.0

        self.in_progress.discard(fact)
        self.known[fact] = cf
        return cf

    def _condition_cf(self, condition):
        if condition.startswith("not "):
            return -self.cf_of(condition[4:])
        return self.cf_of(condition)

    def _fire(self, rule):
        """Evaluate a rule. AND = minimum CF. Stops early (no more questions)
        as soon as one condition falls below the threshold."""
        self.why_stack.append(rule)
        premise = 1.0
        for condition in rule["if"]:
            premise = min(premise, self._condition_cf(condition))
            if premise < THRESHOLD:
                self.why_stack.pop()
                return None
        self.why_stack.pop()
        contribution = premise * rule["cf"]
        self.how.setdefault(rule["then"], []).append((rule["id"], round(contribution, 3)))
        return contribution

    def diagnose(self):
        """Try every goal hypothesis; return [(goal, cf)] sorted by CF."""
        results = [(goal, self.cf_of(goal)) for goal in self.kb.goals]
        return sorted(results, key=lambda gc: gc[1], reverse=True)

    def detected(self, results=None):
        """Scam types at or above the DETECTED threshold. The catch-all
        'unclassified_scam' is only reported if nothing more specific is."""
        results = results if results is not None else self.diagnose()
        found = [g for g, cf in results if cf >= DETECTED]
        specific = [g for g in found if g != "unclassified_scam"]
        return specific if specific else found

    # ---- explanation facility -------------------------------------------
    def explain_why(self, why_stack):
        if not why_stack:
            return "This is a basic fact I need to start the assessment."
        rule = why_stack[-1]
        lines = [f"I am trying rule {rule['id']}: IF {' AND '.join(rule['if'])} "
                 f"THEN {rule['then']} (CF {rule['cf']})."]
        for outer in reversed(why_stack[:-1]):
            lines.append(f"  ...which is needed for rule {outer['id']} to conclude {outer['then']}.")
        return "\n".join(lines)

    def explain_how(self, fact, depth=0):
        pad = "  " * depth
        if fact not in self.how:
            if fact in self.known and self.kb.is_askable(fact):
                return f"{pad}- {fact} = {self.known[fact]:+.2f} (your answer)\n"
            return f"{pad}- {fact}: not established\n"
        text = f"{pad}- {fact} = {self.known.get(fact, 0):+.2f}\n"
        for rule_id, contribution in self.how[fact]:
            rule = next(r for r in self.kb.rules if r["id"] == rule_id)
            text += f"{pad}  via {rule_id} (rule CF {rule['cf']}, contributed {contribution:+.2f}) because:\n"
            for cond in rule["if"]:
                text += self.explain_how(cond.replace("not ", ""), depth + 2)
        return text
