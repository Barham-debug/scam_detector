# Scam Detector: a rule-based expert system for UK banking fraud

COM6008 Knowledge-based Systems in AI, CW1.

The Scam Detector asks a bank customer questions about a suspicious call, message or payment request. It identifies the likely scam type (safe-account, phishing, investment, romance, purchase, invoice redirection, family impersonation, advance fee, and unauthorised card / digital-wallet fraud), says how certain it is, and gives advice based on Take Five, FCA and Report Fraud guidance.

## Run it

Requires Python 3.8+ and no extra packages.

```bash
python scam_detector.py                 # latest rule base (v4)
python scam_detector.py rules_v1.json   # run an earlier version
```

Answer each question with `y`, `p` (probably), `u` (unsure), `pn` (probably not) or `n`. Type `why` at any question to see the rule being tested. At the end, type `how safe_account_scam` (or another scam type) to see the chain of reasoning.

## Tests

```bash
python -m unittest tests/test_engine.py          # 12 unit tests of the inference engine
python tests/run_tests.py rules_v4.json          # 26 scenario tests of the knowledge base
```

See **REFINEMENT_LOG.md** for how the rules were refined from v1 to v4, including new knowledge gathered by interviewing a fraud victim.

## Structure

| File | Role |
|---|---|
| `knowledge/rules_v1.json` … `rules_v4.json` | **Production rules** (33 in v4) with certainty factors: the knowledge base |
| `knowledge/scam_frames.json` | **Frames** for each scam type (description, channel, advice, source) with `is_a` inheritance |
| `knowledge/questions.json` | The questions behind each askable fact |
| `engine.py` | Domain-independent **backward-chaining** inference engine with MYCIN certainty factors and WHY/HOW explanations |
| `scam_detector.py` | Console user interface |
| `tests/` | Scenarios, test runner, unit tests and result tables |

## Disclaimer

This is an educational prototype and is not financial advice. If you are unsure about a request, call **159** to reach your bank's fraud team.
