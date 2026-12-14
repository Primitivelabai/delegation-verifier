"""Reference decisions for synthetic grants. Run with Python 3.9 or newer."""

import argparse
import csv
import itertools
import sys
from math import factorial
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIZES = range(1, 6)
HOLDERS = {"P": "parent", "H": "helper", "D": "helper", "I": "independent"}
PARENT = {"P": None, "H": "P", "D": None, "I": None}
SCENARIOS = {
    "baseline": set(),
    "withdraw_P": {"P"},
    "withdraw_D": {"D"},
    "withdraw_H": {"H"},
    "stop_all": set(PARENT),
}
FIELDS = ["scenario", "holder", "requested_grant", "decision", "used_grant"]


def permitted(parent, revoked, grant):
    """Follow the particular grant's ancestry to its root."""
    while grant is not None:
        if grant in revoked:
            return False
        grant = parent[grant]
    return True


def closure(parent, revoked):
    """Independently expand the withdrawn set downwards to a fixed point."""
    blocked = set(revoked)
    while True:
        more = {child for child, source in parent.items() if source in blocked}
        if more <= blocked:
            return blocked
        blocked.update(more)


def decisions():
    rows = {}
    for scenario, revoked in SCENARIOS.items():
        for grant, holder in HOLDERS.items():
            answer = (
                ("allow", grant)
                if permitted(PARENT, revoked, grant)
                else ("refuse", "-")
            )
            rows[scenario, holder, grant] = answer
    return rows


def compare(stream):
    """Require one observation per request, including the grant actually used."""
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != FIELDS:
        raise ValueError("missing or unexpected CSV header")
    expected = decisions()
    seen = set()
    for line, row in enumerate(reader, 2):
        if len(row) != len(FIELDS):
            raise ValueError(f"row {line}: expected five fields")
        key = tuple(row[:3])
        if key not in expected:
            raise ValueError(f"row {line}: unexpected scenario, holder or grant")
        if key in seen:
            raise ValueError(f"row {line}: duplicate observation for {key}")
        observed = tuple(row[3:])
        if observed != expected[key]:
            raise ValueError(
                f"row {line}: {key} expected {expected[key]}, got {observed}"
            )
        seen.add(key)
    missing = expected.keys() - seen
    if missing:
        raise ValueError(f"missing observations: {sorted(missing)}")
    return len(seen)


def ordered_forests():
    """Each grant is a root or has one earlier parent."""
    for n in SIZES:
        choices = [(None, *range(i)) for i in range(n)]
        for links in itertools.product(*choices):
            yield dict(enumerate(links))


def expected_coverage():
    # n! forests, 2^n initial masks, n possible targets, n queries.
    steps = {n: factorial(n) * (2**n) * n for n in SIZES}
    return (
        sum(factorial(n) for n in SIZES),
        sum(steps.values()),
        sum(n * steps[n] for n in SIZES),
    )


def exhaustive():
    """Compare ancestry checks with incremental removal of descendants."""
    forests = transitions = queries = 0
    for parent in ordered_forests():
        forests += 1
        descendants = {target: closure(parent, {target}) for target in parent}
        for mask in range(1 << len(parent)):
            before = {i for i in parent if mask & (1 << i)}
            previously_blocked = closure(parent, before)
            for target in parent:
                transitions += 1
                after = before | {target}
                blocked = previously_blocked | descendants[target]
                for grant in parent:
                    queries += 1
                    if permitted(parent, after, grant) != (grant not in blocked):
                        raise ValueError(
                            f"mismatch: {parent=}, {before=}, {target=}, {grant=}"
                        )
    return forests, transitions, queries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--observed", type=Path, help="synthetic decision CSV to compare"
    )
    args = parser.parse_args()
    try:
        with (HERE / "expected.csv").open(encoding="utf-8-sig", newline="") as f:
            checked = compare(f)
        print(
            f"PASS  {checked} expected decisions in {len(SCENARIOS)} independent scenarios"
        )
        print("Grant order: P H D I    1 = allow, 0 = refuse")
        for name, revoked in SCENARIOS.items():
            bits = " ".join(str(int(permitted(PARENT, revoked, g))) for g in HOLDERS)
            print(f"  {name:12s} {bits}")
        totals = exhaustive()
        if totals != expected_coverage():
            raise ValueError(f"unexpected coverage: {totals}")
        forests, steps, decisions_checked = totals
        print(
            f"PASS  {forests} ordered forests, {steps} withdrawal steps, "
            f"{decisions_checked} grant decisions"
        )
        if args.observed:
            with args.observed.open(encoding="utf-8-sig", newline="") as f:
                count = compare(f)
            print(f"MATCH  {count} submitted decisions and grant references")
        print(
            "Scope: synthetic permission model only. No product or payment service ran."
        )
    except (OSError, ValueError, csv.Error) as e:
        print(f"CHECK FAILED: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
