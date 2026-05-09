import csv

from .config import TOTAL_RECORDS


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCTION 6 — validate_final_output
# ═══════════════════════════════════════════════════════════════════════════════
def validate_final_output(output_path: str) -> bool:
    """
    Verify the correctness of the merged output file using a streaming
    scan — the file is never fully loaded into memory.

    Only two values are kept in memory at any time: the current record's
    employee_id and the previous record's employee_id (for the sort
    check).  A single integer set tracks seen IDs to detect duplicates
    and, at the end, missing IDs.  Peak memory is O(N) for the ID set,
    but no EmployeeRecord objects are accumulated.

    Checks performed
    ----------------
    1. Record count   — exactly TOTAL_RECORDS rows present.
    2. Sort order     — employee_id strictly increases (no reversals).
    3. No duplicates  — each ID appears exactly once.
    4. No missing IDs — the full range [1 … TOTAL_RECORDS] is present.

    Parameters
    ----------
    output_path : str
        Path to the final merged CSV file.

    Returns
    -------
    bool
        True if all checks pass, False otherwise.
    """
    print(f"\n  Validating '{output_path}' (streaming scan) …")

    count      = 0
    prev_id    = None
    out_of_order = False
    seen_ids: set[int] = set()

    with open(output_path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            eid = int(row["employee_id"])
            count += 1

            # Check 2: sort order (streaming — compare with previous)
            if prev_id is not None and eid <= prev_id:
                out_of_order = True
            prev_id = eid

            # Check 3: duplicates (streaming — set membership)
            seen_ids.add(eid)

    passed = True

    # Check 1: total count
    if count != TOTAL_RECORDS:
        print(f"  ✗ Record count: expected {TOTAL_RECORDS:,}, got {count:,}")
        passed = False
    else:
        print(f"  ✓ Record count: {count:,}")

    # Check 2: sort order
    if out_of_order:
        print("  ✗ Sort order: NOT correctly sorted")
        passed = False
    else:
        print("  ✓ Sort order: correctly sorted (ascending employee_id)")

    # Check 3: duplicates
    duplicate_count = count - len(seen_ids)
    if duplicate_count > 0:
        print(f"  ✗ Duplicates found: {duplicate_count} duplicate IDs")
        passed = False
    else:
        print("  ✓ No duplicate IDs")

    # Check 4: missing IDs
    expected_ids = set(range(1, TOTAL_RECORDS + 1))
    missing = expected_ids - seen_ids
    if missing:
        print(f"  ✗ Missing IDs: {len(missing)} IDs absent "
              f"(first few: {sorted(missing)[:5]})")
        passed = False
    else:
        print(f"  ✓ No missing IDs — full range [1 … {TOTAL_RECORDS:,}] present")

    status = "PASSED ✓" if passed else "FAILED ✗"
    print(f"\n  Validation result: {status}")
    return passed
