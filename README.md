<picture>
  <source media="(max-width: 640px)" srcset="assets/cover-compact.jpg">
  <img src="assets/cover.jpg" width="100%" alt="Delegation verifier by Primitive AI Labs. Which permission did the agent use?">
</picture>

<p align="center">
  <a href="#run-the-verifier"><img src="assets/run.png" alt="Run check" width="130" height="44"></a>
  <a href="#five-scenarios"><img src="assets/scenarios.png" alt="Scenarios" width="130" height="44"></a>
  <a href="#results"><img src="assets/results.png" alt="Results" width="130" height="44"></a>
  <a href="#compare-your-own-simulation"><img src="assets/compare.png" alt="Compare" width="130" height="44"></a>
</p>

**Both receipts show the same simulated $1 payment. Only one records the right permission.**

A helper can pay a supplier under two grants. The owner gave it one directly (`D`). A parent agent delegated the other (`H`). The owner withdraws the parent’s grant, then the helper asks to pay under `D`.

<picture>
  <source media="(max-width: 640px)" srcset="assets/receipts-compact.png">
  <img src="assets/receipts.png" width="100%" alt="Two simulated $1 approvals. Both request D. The first records D and matches. The second records H and fails.">
</picture>

In our [negative control](test_check.py#L50-L53), we change only the recorded grant from `D` to `H`. A check that looks only at the approval would pass both records. The verifier flags the second receipt because it records `H`, which depended on the withdrawn permission, for a request made under `D`.

## Run the verifier

[Download v1.0.0](https://github.com/Primitivelabai/delegation-verifier/archive/refs/tags/v1.0.0.zip), extract the ZIP and run this command in the extracted folder with **Python 3.9 or later**. On Windows, use `python` if that is your Python 3 command.

```sh
python3 check.py
```

The verifier runs offline with synthetic data and the Python standard library. It needs no credentials or payment service. Compare the output with [results.txt](results.txt).

<details>
<summary>Run the ten tests and the short example</summary>

```sh
python3 -B -m unittest -v
python3 example.py
```

The [tests](test_check.py) include the two receipts above. The [example](example.py) prints `[False, False, True, True]` after the owner withdraws the parent’s grant. The four positions correspond to the four grants below.

</details>

## Five scenarios

The owner gives separate grants to the parent (`P`), the helper (`D`) and an independent agent (`I`). Only the helper’s delegated grant (`H`) depends on `P`.

| Change | Parent · P | Helper via parent · H | Helper directly · D | Independent agent · I |
| :--- | :---: | :---: | :---: | :---: |
| No change | Allow | Allow | Allow | Allow |
| Withdraw P | Refuse | **Refuse** | **Allow** | Allow |
| Withdraw D | Allow | **Allow** | **Refuse** | Allow |
| Withdraw H | Allow | Refuse | Allow | Allow |
| Stop all | Refuse | Refuse | Refuse | Refuse |

**Read the two middle columns together.** Withdrawing `P` or `D` leaves the same helper able to pay. Which request succeeds tells us whether the right permission survived. The independent agent helps detect a block on the whole account.

Start each row afresh. Keep the supplier and amount fixed and within budget. Once the change takes effect, submit four separate requests. Each names exactly one grant. The service must use that grant or refuse the request.

## Results

All **20 decisions** matched the [reference table](expected.csv). We also compared two ways of deciding whether a grant remains usable. They agreed on every decision in the synthetic model for one to five grants.

<picture>
  <source media="(max-width: 640px)" srcset="assets/coverage-compact.png">
  <img src="assets/coverage.png" width="100%" alt="Synthetic model coverage. 153 ordered forests, 20,898 withdrawal steps and 102,610 grant decisions.">
</picture>

These counts measure model coverage. They cannot tell us how often a live service would make a mistake.

<details>
<summary>How we counted 102,610 decisions</summary>

[One calculation](check.py#L24-L30) follows the selected grant back to its root. [The other](check.py#L33-L40) starts with withdrawn grants and marks all their descendants. We compare their answers after every possible additional withdrawal, including a repeated withdrawal.

An ordered forest is a set of grants in which each grant is either a root or has one earlier parent. For `n` grants, there are `n!` forests, `2^n` prior withdrawal sets, `n` withdrawal targets and `n` requests per step. Different orders of the same shape count separately.

| Grants | Ordered forests | Withdrawal steps | Decisions |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 2 | 2 |
| 2 | 2 | 16 | 32 |
| 3 | 6 | 144 | 432 |
| 4 | 24 | 1,536 | 6,144 |
| 5 | 120 | 19,200 | 96,000 |
| **Total** | **153** | **20,898** | **102,610** |

</details>

<details>
<summary>Check the symbolic argument with Z3</summary>

This step is optional. If you have the Z3 command line installed, run it in the same folder.

```sh
z3 -smt2 laws.smt2
```

Check the output of [laws.smt2](laws.smt2) as well as its exit status. The expected answers, in order, are `sat`, `unsat`, `unsat`, `unsat`.

1. The control case allows a child grant to remain locally live after its parent’s permission ends.
2. At the root, checking the updated grant agrees with removing paths that contain the withdrawal target.
3. If the two rules agree for the parent, they agree for its child. Together with the root case this gives an induction argument over finite, single-parent chains.
4. A single decision based on the helper’s identity cannot reproduce both grant-specific answers for that helper at the same instant.

The argument assumes Boolean permissions, a fixed finite forest, one applied withdrawal and explicit grant selection. Z3 checks the formulae. Whether an implementation follows them is a separate question.

</details>

## Compare your own simulation

Save one row per request in `observed.csv` using the column names in [expected.csv](expected.csv). Record the grant actually used for each approval and `-` for each refusal. Row order does not matter.

```sh
python3 check.py --observed observed.csv
```

For the first receipt, the relevant row looks like this.

```csv
scenario,holder,requested_grant,decision,used_grant
withdraw_P,helper,D,allow,D
```

To reproduce the second receipt, change the last `D` to `H` in a complete set of 20 rows. The verifier returns a non-zero exit status for a mismatch, a missing row, a duplicate or an unknown observation.

**What can the record establish?** If the service cannot identify the grant it used, the outcome remains unresolved. Comparing the reference file with itself gives no independent evidence.

### Where the model ends

A payment approved before a stop may settle afterwards. A service evaluation would need to record when the user asked to stop, when the service applied the change and when the user received confirmation. This model covers only the states before and after the change. It excludes delivery delays, cancellation of existing jobs, concurrent updates, signatures and provider behaviour.

The [Australian AI Safety Institute report by Gradient Institute, page 39](https://www.industry.gov.au/sites/default/files/2026-08/risks-and-controls-for-multi-agent-systems-report.pdf#page=39) discusses how sub-agents may continue operating after their supervisor stops. Primitive AI Labs designed this example independently.

<details>
<summary>Reproduction notes</summary>

We used Python 3.12.10 and Z3 4.13.4 on Windows x64. Record the revision or archive hash, tool versions, commands, output, exit status and any changes. Please use synthetic data only in public feedback.

</details>

---

<p align="center">
  <a href="https://primitiveai.com.au/"><strong>Primitive AI Labs</strong></a> · Perth, Western Australia · <a href="https://github.com/Primitivelabai/Primitive-open">Primitive Open</a> · <a href="LICENSE">Apache 2.0</a>
</p>

<sub>Cover detail from <a href="https://www.nga.gov/artworks/46474-autumn-hudson-river"><em>Autumn – On the Hudson River</em></a> by Jasper Francis Cropsey, 1860. National Gallery of Art, Washington, Gift of the Avalon Foundation.</sub>
