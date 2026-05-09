# CSE323 — External Merge Sort for Large Employee Records

**Course:** Advanced Database Systems (CSE323)  
**University:** Alamein International University  
**Author:** Abdelrahman Amr Mohamed — Student ID: 21100832

---

## Overview

This project implements the **External Merge Sort** algorithm in Python to sort
16,000 employee records stored across 16 CSV files.  The algorithm is designed
for datasets that cannot fit entirely in memory: it sorts each file individually
in RAM, then merges all sorted files using a min-heap with a limited output
buffer so memory usage stays bounded throughout.

---

## Requirements

- Python **3.10** or later (uses built-in modules only — no `pip install` needed)
- Standard library modules used: `csv`, `heapq`, `os`, `random`, `time`, `dataclasses`

---

## How to Run

```bash
python main.py
```

That's it. The program is fully self-contained and creates all input files
automatically before sorting them.

## Streamlit Demo

For a simple visual demo during discussion, run:

```bash
streamlit run streamlit_app.py
```

The demo shows a raw generated input file before sorting next to the final
merged output after sorting, with quick metrics and a small employee ID chart.

---

## What the Program Does (Five Phases)

| Phase | Description |
|-------|-------------|
| **Phase 1 — Data generation** | Creates `employee_data/` and writes 16 CSV files (`employees_01.csv` … `employees_16.csv`), each containing 1,000 employee records with globally unique, randomly distributed IDs |
| **Phase 2 — Sort each file in memory** | Reads each raw file, sorts it by `employee_id` ascending using Timsort, and writes a `_sorted` copy |
| **Phase 3 — Multi-way merge** | Opens all 16 sorted files simultaneously and merges them into `employees_sorted.csv` using a 16-entry min-heap |
| **Phase 4 — Overflow / buffered flushing** | Embedded inside Phase 3: merged records are held in a 500-record buffer and flushed to disk when full, preventing memory overflow |
| **Phase 5 — Validation** | Streams through the final output file and checks: correct record count, ascending sort order, no duplicate IDs, no missing IDs |

---

## Files Generated

```
external_merge_sort/
├── main.py                     ← entry point
├── streamlit_app.py            ← visual before/after demo
├── README.md                   ← this file
├── docs/
│   └── CSE323_External_Merge_Sort_Report.docx
├── src/
│   ├── __init__.py
│   ├── config.py               ← constants and sample data pools
│   ├── models.py               ← EmployeeRecord and Timer
│   ├── generator.py            ← random input generation
│   ├── file_io.py              ← CSV read/write helpers
│   ├── sorter.py               ← per-file in-memory sorting
│   ├── merger.py               ← multi-way merge with heap/buffer
│   ├── validator.py            ← final output validation
│   └── pipeline.py             ← orchestration and timing summary
├── employees_sorted.csv        ← final merged output (16,000 records, generated)
└── employee_data/              ← generated raw and sorted intermediate files
    ├── employees_01.csv        ← raw unsorted input files (×16)
    ├── employees_01_sorted.csv ← sorted intermediate files (×16)
    ├── …
    ├── employees_16.csv
    └── employees_16_sorted.csv
```

---

## Expected Output

```
=======================================================
  CSE323 — External Merge Sort
  16 files × 1000 records = 16,000 total
=======================================================

[ Phase 1 ] Data generation …
  Generated 16 files × 1000 records = 16,000 total records in 'employee_data/'
  ✓ Phase 1 — Data generation            0.07xx s

[ Phase 2 ] Sort each file in memory …
  Sorted 16 files (Timsort, O(n log n) each)
  ✓ Phase 2 — Sort each file in memory   0.07xx s

[ Phase 3 ] Multi-way merge (min-heap) …
  Merged 16 sorted files → 'employees_sorted.csv'
  Total records written : 16,000
  Buffer flushes        : 32 (buffer limit = 500 records)
  ✓ Phase 3 — Multi-way merge            0.08xx s

[ Phase 5 ] Validation …
  Validating 'employees_sorted.csv' (streaming scan) …
  ✓ Record count: 16,000
  ✓ Sort order: correctly sorted (ascending employee_id)
  ✓ No duplicate IDs
  ✓ No missing IDs — full range [1 … 16,000] present

  Validation result: PASSED ✓

  Final sorted file: 'employees_sorted.csv'
  All checks passed. Project complete.
```

> **Note:** Exact timing values vary by machine.

---

## Configuration (`src/config.py`)

| Constant | Default | Purpose |
|----------|---------|---------|
| `NUM_FILES` | `16` | Number of input files |
| `RECORDS_PER_FILE` | `1000` | Records per input file |
| `MERGE_BUFFER_LIMIT` | `500` | Max records in memory during merge before flushing to disk |
| `RANDOM_SEED` | `42` | Seed for reproducible random data (change for different datasets) |

---

## Employee Record Structure

| Field | Type | Description |
|-------|------|-------------|
| `employee_id` | `int` | Unique identifier (1 – 16,000); **sort key** |
| `last_name` | `str` | Family name |
| `first_name` | `str` | Given name |
| `department` | `str` | Organisational unit |
| `salary` | `float` | Annual salary in USD |

---

## Time Complexity

| Phase | Complexity | Notes |
|-------|-----------|-------|
| Sort phase | O(K · n log n) | K=16 files, n=1,000 records each |
| Merge phase | O(N log K) | ~2N heap ops; N=16,000, K=16 |
| Validation | O(N) | Single streaming pass |
| **Overall** | **O(N log N)** | Sort phase dominates |
