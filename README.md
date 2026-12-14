<sub><a href="https://primitiveai.com.au/"><strong>PRIMITIVE AI LABS</strong></a>　/　 PERTH, WESTERN AUSTRALIA</sub>

# Revoking access after delegation

A helper has two ways to pay the same supplier. One permission comes directly from the account owner. The other comes through a parent agent.

**Can the owner withdraw one permission and leave the other intact?** Keep the helper, supplier and $1 amount fixed. Make a fresh request under each permission. Then reset the test and change which permission the owner withdraws.

| Permission withdrawn | Using the delegated grant | Using the direct grant |
| :--- | :---: | :---: |
| Parent’s grant | **Refuse** | Allow |
| Helper’s direct grant | Allow | **Refuse** |

The helper can still pay in both scenarios. A payment record alone cannot tell us whether the right permission survived.

[Run the verifier](#run-the-verifier)　·　[Inspect the 20 decisions](expected.csv)　·　[Read the results](results.txt)　·　[Compare your own simulation](#compare-your-own-simulation)

## Run the verifier

[Download version 1.0.0](https://github.com/Primitivelabai/delegation-verifier/archive/refs/tags/v1.0.0.zip) and extract the ZIP. In that folder, run one command with Python 3.9 or later. On Windows, use `python` if that is your Python 3 command.

```sh
python3 check.py
```

The check runs offline with the Python standard library. It uses synthetic data and needs no credentials, live accounts or payment service.

| What we checked | Result |
| :--- | :--- |
| Four requests in each of five scenarios | All 20 matched the reference table |
| Two ways to evaluate grants, with up to five grants at a time | All 102,610 decisions agreed |
| An allowed request recorded against the wrong grant | The [negative control](test_check.py#L50-L53) rejected the record |

Compare the output with [results.txt](results.txt). Run `python3 -B -m unittest -v` for the negative control and nine other tests. The [short example](example.py) prints `[False, False, True, True]` after the owner withdraws the parent’s grant.

## Read the five scenarios

Each request names exactly one grant. The service must use that grant or refuse the request. Assume that the supplier and amount are permitted and that enough budget remains. Start each row afresh, wait for the change to take effect and submit all four requests.

| Change | Parent · P | Helper via parent · H | Same helper directly · D | Independent agent · I |
| :--- | :---: | :---: | :---: | :---: |
| No change | Allow | Allow | Allow | Allow |
| Withdraw P | Refuse | **Refuse** | **Allow** | Allow |
| Withdraw D | Allow | **Allow** | **Refuse** | Allow |
| Withdraw H | Allow | Refuse | Allow | Allow |
| Stop all | Refuse | Refuse | Refuse | Refuse |

H depends on P. The owner issued P, D and I separately. D helps detect a blanket block on the helper. I helps detect a blanket block on the account.

## Compare your own simulation

Use the column names in [expected.csv](expected.csv). Save a separate `observed.csv` with one row for each request. Record the grant actually used for each approval and `-` for each refusal. Row order does not matter.

```sh
python3 check.py --observed observed.csv
```

For example, after withdrawing P, the helper’s request under D should still succeed. These two records report the same decision.

```csv
scenario,holder,requested_grant,decision,used_grant
withdraw_P,helper,D,allow,D
withdraw_P,helper,D,allow,H
```

The first data row matches. The second fails because it records use of H after P was withdrawn. Use one row or the other in a complete set of 20. The verifier also rejects missing, duplicate or unknown observations and returns a non-zero exit status.

**What counts as evidence?** If the service cannot identify the permission it used, we leave the outcome unresolved. Comparing the reference file with itself gives no independent evidence.

A service evaluation would also need to distinguish the user’s request to stop, the time the service applied it and the confirmation the user received. A payment approved earlier may settle later. This model covers only the states before a change and after it takes effect.

## How the comparison works

[One calculation](check.py) walks from the selected grant back to its root. The other starts at withdrawn grants and marks all their descendants. The verifier compares the two answers for every ordered forest of one to five grants, every prior withdrawal set, every target of an additional withdrawal and every requested grant. A withdrawal may be repeated.

With `n` grants, each grant is a root or has one earlier parent. There are `n!` such forests, `2^n` prior withdrawal sets, `n` withdrawal targets and `n` queries. Summing over the five sizes gives **153 forests, 20,898 withdrawal steps and 102,610 decisions**. Equivalent shapes in different orders count separately. These counts measure model coverage. They do not estimate a real service’s error rate.

## Optional symbolic check

If the Z3 command line is available, run the following in the same directory. The Python checks do not need Z3.

```sh
z3 -smt2 laws.smt2
```

[laws.smt2](laws.smt2) should print `sat`, `unsat`, `unsat`, `unsat`, in that order. Check the text as well as the exit status.

1. A control case confirms that the assumptions allow a live child whose parent permission has ended.
2. For a root grant, Z3 finds no disagreement between checking the updated grant and removing paths containing the target.
3. Assuming those two answers agree for the parent, Z3 finds no disagreement for its child. Together with the root case this gives an induction argument over finite, single-parent chains.
4. A rule that can see only the identity of the helper cannot produce two different decisions for that same helper at the same instant. The requested grant matters.

The symbolic argument assumes Boolean permissions, a fixed finite forest, a single applied withdrawal and explicit grant selection. Z3 checks the formulae. No equivalence between those formulae and a product implementation has been established. Delivery delays, cancellation of existing jobs, concurrent updates, signatures and provider behaviour fall outside the model.

## Context

The [Australian AI Safety Institute report by Gradient Institute, page 39](https://www.industry.gov.au/sites/default/files/2026-08/risks-and-controls-for-multi-agent-systems-report.pdf#page=39) discusses how sub-agents may continue operating after their supervisor stops. Primitive AI Labs designed this example independently.

Local verification used Python 3.12.10 and Z3 4.13.4 on Windows x64. If reproducing, record the revision or archive hash, versions, commands, output, exit status and any changes. Public feedback should contain synthetic data only.

[Primitive AI Labs](https://primitiveai.com.au/)　·　[Apache License 2.0](LICENSE)
