# Testing and Refinement Log

The rule base was tested against 26 scenarios (`tests/scenarios.py`). They were written from published case descriptions (UK Finance, Take Five, FCA ScamSmart) **before** the system was run:

- 19 scam cases (T01–T19), including harder edge cases and one **real case** from a knowledge-elicitation interview (T17)
- 7 genuine situations that must **not** be flagged (N01–N07), to catch false alarms

T17–T19 and N07 were added after the interview (Refinement 3). All versions were re-run on the full set of 26.

A scenario passes only if the set of scam types the system reports (CF ≥ 0.5) matches the expected set exactly. Full result tables are in `tests/results_v1.md` to `results_v4.md`.

## Summary

| Version | Rules | Original 22 scenarios | All 26 scenarios | Avg. questions (26) | Change |
|---|---|---|---|---|---|
| v1.0 | 24 | 19 / 22 | 20 / 26 | 14.0 | Initial rule base from published guidance |
| v2.0 | 27 | 22 / 22 | 23 / 26 | 15.6 | Fixed 2 missed scams and 1 false alarm |
| v3.0 | 27 | 22 / 22 | 23 / 26 | 14.5 | Reordered conditions to ask fewer questions |
| v4.0 | 33 | 22 / 22 | **26 / 26** | 16.1 | New knowledge from a fraud-victim interview |

(The question averages in the Refinement 2 section below were measured on the original 22 scenarios.)

## Refinement 1: v1 → v2 (accuracy)

| Failed test | What went wrong | Diagnosis | Fix |
|---|---|---|---|
| T14 Police "courier" scam | Nothing reported | No question about being asked to withdraw cash or use a courier. The fallback rule R24 (impersonation + pressure) gave CF 0.8 × 0.6 = 0.48, just under the 0.5 threshold. | New question `asks_withdraw_cash_or_courier` and rule **R25**. R24's CF raised from 0.6 to **0.75**, because Take Five treats impersonation combined with pressure as a strong scam signal. |
| T16 Remote-access scam | Nothing reported | No knowledge about remote-access software, which is a common tactic in bank-impersonation scams. | New question `asks_install_remote_app` and rule **R26**. |
| N03 Verified change of supplier bank details | **False alarm**: invoice redirection reported at CF 0.90 | v1 could not represent the advice the system itself gives ("phone the supplier on a known number"), so a correctly verified change still looked like a scam. | New question `details_verified_independently` and **R27**, a *disconfirming* rule with **negative CF (−0.9)**. Combined with R20 (+0.9), MYCIN's formula gives CF 0. If the user answers "unsure", R27 does not fire and the warning stays. |

All 22 scenarios passed in v2, and the existing 19 passes were unaffected (no regressions).

## Refinement 2: v2 → v3 (efficiency)

v2 was accurate but asked up to 22 questions, which is tiring for a worried user.

**Hypothesis A (rejected):** put the *most specific* condition first in each rule, so a rule fails quickly.
Result: the average **rose** from 16.2 to 17.4 questions. Specific facts are each used by only one rule, so a "no" removes only that rule, while shared facts still get asked later anyway.

**Hypothesis B (accepted):** put the *shared gating* condition first (e.g. `claims_bank_or_police` in R10 and R26, `claims_known_supplier` in R27). One "no" then rules out several rules at once. This is the same principle as choosing high-information splits in a decision tree.
Result: the average fell to **15.1** (−7%) with 22/22 still passing. This also exposed a v2 inefficiency: R27 asked about changed bank details even when no invoice was involved.

## Refinement 3: v3 → v4 (new knowledge from a real case)

**Knowledge elicitation.** I interviewed a fraud victim (the author) about a real case. Key facts captured:

- About £10.50 a month was taken from a card through a digital wallet (Apple Pay) and labelled as a **subscription**.
- An Apple Pay notification arrived for **every** payment, but the fraud went unnoticed for **7 months**, because small regular amounts look normal.
- The card details were probably taken when shopping on an **unfamiliar website**.
- When it was reported, the bank's first-line staff did not treat it as fraud; it looked like a forgotten subscription. After investigation the bank refunded everything, cancelled and reissued the card, and paid £100 compensation for mishandling the case.

**Test result.** v3 **detected nothing** for this case (T17). Its knowledge only covered *authorised* push-payment scams, where the victim is tricked into paying. This case is *unauthorised* fraud, with no contact from the criminal at all, which UK Finance reports as a separate category. The gap was in the knowledge base, not the engine.

**Fix.** A new goal, `unauthorised_card_fraud`, with 5 new questions and 6 new rules (R28–R33):

| Rule | Purpose |
|---|---|
| R28, R29 | Intermediate fact `card_compromised` (unfamiliar website, CF 0.6; unknown device in wallet, CF 0.9) |
| R30 | Unrecognised payment AND **not** possibly signed up (negated condition), CF 0.75 |
| R31 | Unrecognised payment AND card compromised, CF 0.85 |
| R32 | Unrecognised payment AND small recurring amount, the "low and slow" pattern, CF 0.5 |
| R33 | **Disconfirming** rule (CF −0.6): the customer may have signed up, e.g. a forgotten free trial. This is the explanation the bank first assumed, so it guards against false alarms (N07). |

The advice frame includes the customer's legal rights: under the Payment Services Regulations 2017 (regs 74 and 76) the bank must refund unauthorised payments if they are reported without undue delay and within 13 months.

**Result.** v4 passes 26/26. The real case scores CF 0.91. A forgotten trial (N07) is correctly not flagged. A user who is *unsure* whether they signed up (T19) gets a cautious 0.50, so they are still told to check with their bank. No earlier scenario regressed.

**Cost.** The average rose to 16.1 questions. The new branch is gated by one question ("unrecognised payment?"), so users with other problems are asked just one extra question. This makes the case for the triage question below even stronger.

**Reflection.** Published guidance alone produced a system blind to a whole category of fraud that had actually happened to its developer. Testing with a real case exposed the gap. This is the knowledge-acquisition bottleneck in practice: an expert system only knows what its knowledge engineer thought to ask about.

## Remaining limitations (future work)

- The system still asks about 15 questions. An opening triage question ("Is this about a call, a message, an investment, a purchase or an invoice?") could remove whole groups of rules up front.
- The CFs are expert judgement taken from published guidance, not statistically fitted. With access to bank fraud data, they could be calibrated, or the rules replaced by a Bayesian network.
- 22 scenarios is a small test set. A next step would be to have a fraud professional review the rules and write blind test cases.
