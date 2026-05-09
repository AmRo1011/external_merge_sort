"""
========================================================================
CSE323 — Advanced Database Systems
Project: External Merge Sort for Large Employee Records
Author : Abdelrahman Amr Mohamed (21100832)
         Alamein International University
Date   : May 2026
========================================================================

Algorithm Overview
------------------
External Merge Sort works in five numbered phases as printed at runtime:

  Phase 1 – Data Generation
    16 CSV files are created, each containing 1,000 employee records
    with globally unique, randomly distributed IDs.

  Phase 2 – Sort Each File in Memory
    Each of the 16 files is loaded into memory individually, sorted by
    employee_id in ascending order using Python's built-in Timsort
    (O(n log n)), and written back as a sorted CSV.

  Phase 3 – Multi-Way Merge
    A min-heap (heapq) is used to perform a 16-way merge.  Only ONE
    record per file lives in the heap at any time, so total heap size
    is always ≤ 16 entries regardless of dataset size.

  Phase 4 – Overflow Handling / Buffered Flushing
    Merged records accumulate in an output buffer (MERGE_BUFFER_LIMIT).
    When the buffer is full it is flushed to disk, preventing memory
    overflow even for arbitrarily large datasets.

  Phase 5 – Validation
    The final output file is verified: record count, sort order,
    no duplicates, and no missing IDs — all via a streaming scan.

Why Employee ID as the sort key?
---------------------------------
  • IDs are integers → fast O(1) integer comparisons (no locale/case
    issues as with Last Name sorting).
  • IDs are guaranteed unique → no tie-breaking logic needed.
  • A file sorted by integer ID can support efficient in-memory binary
    search (O(log N)) once data is loaded into a list or array, or via
    database/index structures.  Note: binary search is NOT directly
    applicable to a plain CSV file on disk, which must be scanned
    sequentially unless a fixed-width or indexed format is used.
  • Time complexity analysis is clean: each comparison is O(1).

Time complexity
---------------
  Sort phase : O(k · n log n)  where k=16 files, n=1,000 records/file
  Merge phase: O(N log k)      where N=16,000 total records, k=16 files
               Each record causes exactly one pop and at most one push,
               giving ~2N heap operations total → O(N log k).
  Overall    : O(N log N)      dominated by sort phase
"""

import sys

from .config import NUM_FILES, OUTPUT_FILE, RECORDS_PER_FILE, TOTAL_RECORDS
from .generator import generate_random_files
from .merger import multi_way_merge
from .models import Timer
from .sorter import sort_individual_files
from .validator import validate_final_output


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCTION 7 — measure_execution_time  (report helper)
# ═══════════════════════════════════════════════════════════════════════════════
def measure_execution_time() -> None:
    """
    Print a formatted summary of all recorded timing measurements.
    Timings are populated by the Timer context manager used throughout
    the pipeline.
    """
    print("\n" + "═" * 55)
    print("  EXECUTION TIME SUMMARY")
    print("═" * 55)

    labels = [
        "Phase 1 — Data generation",
        "Phase 2 — Sort each file in memory",
        "Phase 3 — Multi-way merge",
        "Phase 5 — Validation",
    ]

    total = 0.0
    for label in labels:
        t = Timer.results.get(label, 0.0)
        total += t
        bar_len = int(t * 60)          # scale bar for visual comparison
        bar = "█" * min(bar_len, 40)
        print(f"  {label:<30} {t:>7.4f}s  {bar}")

    print("─" * 55)
    print(f"  {'Total pipeline':<30} {total:>7.4f}s")
    print("═" * 55)


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN PIPELINE
# ═══════════════════════════════════════════════════════════════════════════════
def run_pipeline() -> None:
    print("=" * 55)
    print("  CSE323 — External Merge Sort")
    print(f"  {NUM_FILES} files × {RECORDS_PER_FILE} records = "
          f"{TOTAL_RECORDS:,} total")
    print("=" * 55 + "\n")

    # ── Phase 1: Data generation ──────────────────────────────────────────────
    print("[ Phase 1 ] Data generation …")
    with Timer("Phase 1 — Data generation"):
        file_paths = generate_random_files()

    # ── Phase 2: Sort each file in memory ────────────────────────────────────
    print("\n[ Phase 2 ] Sort each file in memory …")
    with Timer("Phase 2 — Sort each file in memory"):
        sorted_paths = sort_individual_files(file_paths)

    # ── Phase 3: Multi-way merge ──────────────────────────────────────────────
    print("\n[ Phase 3 ] Multi-way merge (min-heap) …")
    with Timer("Phase 3 — Multi-way merge"):
        multi_way_merge(sorted_paths, OUTPUT_FILE)

    # ── Phase 4 is embedded inside multi_way_merge (buffered flushing) ───────
    # The overflow/buffer flush events are reported by multi_way_merge() above.

    # ── Phase 5: Validation ───────────────────────────────────────────────────
    print("\n[ Phase 5 ] Validation …")
    with Timer("Phase 5 — Validation"):
        success = validate_final_output(OUTPUT_FILE)

    # ── Timing report ─────────────────────────────────────────────────────────
    measure_execution_time()

    if success:
        print(f"\n  Final sorted file: '{OUTPUT_FILE}'")
        print("  All checks passed. Project complete.\n")
    else:
        print("\n  ✗ One or more validation checks failed.\n")
