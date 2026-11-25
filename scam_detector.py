"""
Scam Detector - a rule-based expert system that helps UK bank customers decide
whether a call, message or payment request is likely to be a scam.

Run:  python scam_detector.py            (uses the latest rule base)
      python scam_detector.py rules_v1.json
"""

import sys
from engine import KnowledgeBase, Engine, DETECTED

ANSWERS = {
    "y": 1.0, "yes": 1.0,
    "p": 0.6, "probably": 0.6,
    "u": 0.0, "unsure": 0.0, "?": 0.0,
    "pn": -0.6, "probably not": -0.6,
    "n": -1.0, "no": -1.0,
}

engine = None  # set in main() so ask() can reach the explanation facility


def ask(fact, question, why_stack):
    while True:
        print(f"\n{question}")
        reply = input("  [y]es / [p]robably / [u]nsure / [pn] probably not / [n]o / why > ").strip().lower()
        if reply == "why":
            print(engine.explain_why(why_stack))
            continue
        if reply in ANSWERS:
            return ANSWERS[reply]
        print("  Please type y, p, u, pn, n or why.")


def main():
    global engine
    rules_file = sys.argv[1] if len(sys.argv) > 1 else "rules_v4.json"
    kb = KnowledgeBase(rules_file)
    engine = Engine(kb, ask)

    print("=" * 64)
    print(f" SCAM DETECTOR  -  UK banking fraud expert system (rules v{kb.version})")
    print("=" * 64)
    print("Answer a few questions about the call, message or payment request.")
    print("Type 'why' at any question to see why it is being asked.")
    print("This tool gives guidance only. If in doubt, call 159 to reach your bank.")

    results = engine.diagnose()
    found = engine.detected(results)
    possible = [(g, cf) for g, cf in results
                if 0.2 <= cf < DETECTED and g not in found and g != "unclassified_scam"]

    print("\n" + "=" * 64)
    if found:
        for goal in found:
            frame = kb.frame(goal)
            cf = engine.known[goal]
            print(f"\nLIKELY: {frame['name']}  (certainty {cf:.0%})")
            print(f"  {frame['description']}")
            print("  What to do:")
            for tip in frame["advice"]:
                print(f"   * {tip}")
            print(f"  Source: {frame['source']}")
    else:
        print("\nNo strong scam pattern detected from your answers.")
        print("Still: never share your PIN or passcodes, and call 159 if unsure.")
    for goal, cf in possible:
        print(f"\nPOSSIBLE: {kb.frame(goal)['name']} (certainty {cf:.0%}) - be cautious.")

    print(f"\n({engine.questions_asked} questions asked)")
    while True:
        reply = input("\nType 'how <scam_type>' for an explanation, or press Enter to quit > ").strip()
        if not reply:
            break
        words = reply.lower().split()
        if words[0] != "how":
            print("  Type 'how' to explain the result, or 'how <scam_type>' (e.g. how phishing_scam).")
            continue
        targets = words[1:] or found or [g for g, _ in possible]
        if not targets:
            print("  No scam was concluded, so there is no reasoning chain to show.")
        for target in targets:
            if target not in kb.goals:
                print(f"  Unknown scam type '{target}'. Choose from: {', '.join(kb.goals)}")
                continue
            print(engine.explain_how(target))


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nConsultation ended.")
