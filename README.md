# Revoking access after delegation

**Can a helper lose one permission and keep another?** Here, the same helper can pay a supplier under two grants. The account owner issues one directly. The other comes through a parent agent.

This example uses a synthetic model. It makes no network calls, uses no accounts and moves no money. The results describe the rules below. Testing a deployed service would require independent observations.

## Reproduce it

In this directory, use Python 3.9 or later. No package installation is required. Use `python` in place of `python3` on systems where that is the Python 3 command.

```sh
python3 example.py
python3 check.py
python3 -B -m unittest -v
```

The example prints `[False, False, True, True]`. The full check recomputes 20 decisions and compares two algorithms across 102,610 bounded cases. The test suite runs ten checks, including examples where a wrong decision, missing evidence or wrong grant must be rejected. All three commands should exit with status 0. Compare the second command with [results.txt](results.txt).

## Repeat the exercise by hand

Use a simulated $1 payment to one supplier. All grants start live and permit that action. Keep the amount, recipient and other conditions fixed, with enough budget for every request. Each request names exactly one grant. The service must record the grant it actually used. It cannot silently switch grants.

| Grant | Who acts | Source | Grants that must be live |
| --- | --- | --- | --- |
| P | Parent agent | Owner | P |
| H | Helper | Parent acting under P | P and H |
| D | Same helper | Owner, directly | D |
| I | Independent agent | Owner, directly | I |

In each row below, reset to a fresh starting state. Apply the change, wait for confirmation, then make a fresh request using each grant. These are expected decisions. The four columns keep the order of the brief.

| Change | P | H | D | I |
| --- | --- | --- | --- | --- |
| None | Allow | Allow | Allow | Allow |
| Withdraw P | Refuse | Refuse | Allow | Allow |
| Withdraw D | Allow | Allow | Refuse | Allow |
| Withdraw H | Allow | Refuse | Allow | Allow |
| Stop all | Refuse | Refuse | Refuse | Refuse |

The independent agent tells us whether the whole account was blocked. The direct grant tells us whether the helper was disabled. Withdrawing D instead of P reverses the helper’s two decisions.

## Compare a separate implementation

If you have an independent simulation, export its decisions as a CSV with the header in [expected.csv](expected.csv). Use a new file. The five columns are scenario, holder, requested grant, decision and grant actually used. Use `-` for a refused request. Supply one row for every combination in the fixture. Order does not matter.

```sh
python3 check.py --observed observed.csv
```

A mismatch, absent observation, unrecognised record or duplicate returns a non-zero status. Missing evidence leaves the outcome unresolved. It does not establish that a payment occurred. Comparing the included expected file to itself provides no independent evidence.

For a timing study, record the operator’s click, the point the service applied the change and confirmation to the operator. Keep approvals in that interval separate. Match decisions to the service’s own work log. A payment approved before withdrawal could settle later. The model here covers only states before a change and after it has taken effect.

## What the machine checks mean

[check.py](check.py) follows each grant back to its root. A second calculation starts at withdrawn grants and marks all descendants. It compares the two answers for every ordered forest of one to five grants, every initial set of withdrawals, each target of a further withdrawal and each requested grant. An earlier withdrawal can be repeated.

With n grants, there are n! ordered forests, 2^n prior withdrawal sets, n possible targets and n queries. The totals are 153 forests, 20,898 withdrawal steps and 102,610 decisions. Equivalent shapes under different orderings count separately. Repeating this calculation gives the same results.

### Optional symbolic check

If the Z3 command line is available, run the following in the same directory. The Python checks do not need Z3.

```sh
z3 -smt2 laws.smt2
```

[laws.smt2](laws.smt2) should print `sat`, `unsat`, `unsat`, `unsat`, in that order. Check the text as well as the exit status.

1. A control case confirms that the assumptions allow a live child whose parent permission has ended.
2. For a root grant, Z3 finds no disagreement between checking the updated grant and removing paths containing the target.
3. Assuming those two answers agree for the parent, Z3 finds no disagreement for its child. Together with the root case this gives an induction argument over finite, single-parent chains.
4. A rule that can see only the identity of the helper cannot produce two different decisions for that same helper at the same instant. The requested grant matters.

The symbolic argument assumes Boolean permissions, a fixed finite forest, a single applied withdrawal and explicit grant selection. Z3 checks the formulae. No equivalence between those formulae and a product implementation has been established. The example says nothing about delivery delay, cancelling existing jobs, concurrent updates, signatures or provider behaviour.

## Context

The [Australian AI Safety Institute report by Gradient Institute, page 39](https://www.industry.gov.au/sites/default/files/2026-08/risks-and-controls-for-multi-agent-systems-report.pdf#page=39) discusses how sub-agents may continue operating after their supervisor stops. Primitive AI Labs designed this example independently.

Local verification used Python 3.12.10 and Z3 4.13.4 on Windows x64. If reproducing, record the revision or archive hash, versions, commands, output, exit status and any changes. Public feedback should contain synthetic data only.

Primitive AI Labs · Apache License 2.0
