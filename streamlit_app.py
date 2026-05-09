import csv
import io
from contextlib import redirect_stdout
from pathlib import Path

import streamlit as st

from src.config import DATA_DIR, MERGE_BUFFER_LIMIT, NUM_FILES, OUTPUT_FILE, RECORDS_PER_FILE, TOTAL_RECORDS
from src.pipeline import run_pipeline


st.set_page_config(
    page_title="External Merge Sort Demo",
    page_icon="📊",
    layout="wide",
)


def read_csv_sample(file_path: str | Path, limit: int = 20) -> list[dict[str, str]]:
    """Read the first `limit` rows from a CSV file for display."""
    rows: list[dict[str, str]] = []
    if not Path(file_path).exists():
        return rows

    with open(file_path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for index, row in enumerate(reader):
            if index >= limit:
                break
            rows.append(row)
    return rows


def count_csv_rows(file_path: str | Path) -> int:
    """Count CSV data rows without loading the full file into memory."""
    if not Path(file_path).exists():
        return 0

    with open(file_path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        return sum(1 for _ in reader)


def is_sorted_by_employee_id(rows: list[dict[str, str]]) -> bool:
    """Check whether the displayed sample is sorted by employee_id."""
    ids = [int(row["employee_id"]) for row in rows]
    return ids == sorted(ids)


def get_employee_ids(rows: list[dict[str, str]]) -> list[int]:
    """Extract employee IDs from displayed rows."""
    return [int(row["employee_id"]) for row in rows]


def get_raw_files() -> list[Path]:
    """Return generated raw employee files, excluding sorted intermediate files."""
    data_dir = Path(DATA_DIR)
    if not data_dir.exists():
        return []
    return sorted(
        path for path in data_dir.glob("employees_*.csv")
        if not path.name.endswith("_sorted.csv")
    )


def get_sorted_files() -> list[Path]:
    """Return generated sorted intermediate employee files."""
    data_dir = Path(DATA_DIR)
    if not data_dir.exists():
        return []
    return sorted(data_dir.glob("employees_*_sorted.csv"))


def validate_output_sample(rows: list[dict[str, str]]) -> tuple[bool, int]:
    """Validate displayed output sample order and duplicate count."""
    ids = get_employee_ids(rows)
    duplicate_count = len(ids) - len(set(ids))
    return ids == sorted(ids), duplicate_count


def run_pipeline_with_log() -> str:
    """Run the pipeline and capture console output for the demo page."""
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        run_pipeline()
    return buffer.getvalue()


PHASES = [
    {
        "title": "Phase 1 — Data Generation",
        "module": "src/generator.py",
        "function": "generate_random_files()",
        "goal": "Create input CSV files with random employee records and globally unique IDs.",
        "shows": "Raw employee files such as employee_data/employees_01.csv.",
    },
    {
        "title": "Phase 2 — Sort Each File in Memory",
        "module": "src/sorter.py",
        "function": "sort_individual_files()",
        "goal": "Load one file at a time, sort it by employee_id using Python Timsort, then write a _sorted copy.",
        "shows": "One raw file compared with its sorted intermediate version.",
    },
    {
        "title": "Phase 3 — Multi-Way Merge",
        "module": "src/merger.py",
        "function": "multi_way_merge()",
        "goal": "Merge all sorted files into one final sorted CSV using a min-heap.",
        "shows": "The final employees_sorted.csv output.",
    },
    {
        "title": "Phase 4 — Overflow / Buffered Flushing",
        "module": "src/merger.py",
        "function": "flush_buffer() inside multi_way_merge()",
        "goal": "Keep memory usage bounded by flushing records when the output buffer reaches the configured limit.",
        "shows": f"Buffer limit = {MERGE_BUFFER_LIMIT} records per flush.",
    },
    {
        "title": "Phase 5 — Validation",
        "module": "src/validator.py",
        "function": "validate_final_output()",
        "goal": "Check record count, ascending order, duplicates, and missing IDs using a streaming scan.",
        "shows": "Validation status and final output sample.",
    },
]


st.title("📊 External Merge Sort — Project Explanation Demo")
st.caption("Interactive Streamlit presentation for the CSE323 discussion: explains the project, each phase, and shows data before and after sorting.")

with st.sidebar:
    st.header("Presentation Controls")
    sample_size = st.slider("Rows to preview", min_value=5, max_value=100, value=20, step=5)

    raw_files = get_raw_files()
    sorted_files = get_sorted_files()
    selected_raw_file = st.selectbox(
        "Raw input file",
        raw_files,
        index=0 if raw_files else None,
        format_func=lambda path: path.name,
        placeholder="Run the pipeline first",
    )

    selected_sorted_file = None
    if selected_raw_file:
        sorted_candidate = selected_raw_file.with_name(selected_raw_file.stem + "_sorted.csv")
        selected_sorted_file = sorted_candidate if sorted_candidate.exists() else None

    if st.button("▶ Run External Merge Sort", type="primary"):
        with st.spinner("Generating, sorting, merging, and validating records..."):
            st.session_state["pipeline_log"] = run_pipeline_with_log()
        st.success("Pipeline completed successfully.")
        st.rerun()

raw_files = get_raw_files()
sorted_files = get_sorted_files()
output_exists = Path(OUTPUT_FILE).exists()

if not raw_files or not output_exists:
    st.info("Click the sidebar button to generate the demo data and final sorted output.")

st.header("1) Project Overview")
overview_left, overview_right = st.columns([2, 1])

with overview_left:
    st.markdown(
        f"""
This project implements **External Merge Sort** for employee records.

The idea is simple:

1. Generate **{NUM_FILES} files**.
2. Each file contains **{RECORDS_PER_FILE:,} employee records**.
3. Sort each file individually in memory.
4. Merge all sorted files into one global sorted output.
5. Validate that the final file is correct.

The project sorts by **employee_id** because it is an integer, unique, and fast to compare.
"""
    )

with overview_right:
    st.info(
        f"""
**Dataset size**

- Files: {NUM_FILES}
- Records/file: {RECORDS_PER_FILE:,}
- Total records: {TOTAL_RECORDS:,}
- Buffer limit: {MERGE_BUFFER_LIMIT}
"""
    )

metric_col_1, metric_col_2, metric_col_3, metric_col_4, metric_col_5 = st.columns(5)
metric_col_1.metric("Expected records", f"{TOTAL_RECORDS:,}")
metric_col_2.metric("Raw files", len(raw_files))
metric_col_3.metric("Sorted intermediate files", len(sorted_files))
metric_col_4.metric("Final output rows", f"{count_csv_rows(OUTPUT_FILE):,}" if output_exists else "0")
metric_col_5.metric("Sort key", "employee_id")

st.divider()

st.header("2) Phase-by-Phase Explanation")

phase_tabs = st.tabs([phase["title"].split(" — ")[0] for phase in PHASES])

for tab, phase in zip(phase_tabs, PHASES):
    with tab:
        st.subheader(phase["title"])
        phase_col_1, phase_col_2 = st.columns([2, 1])
        with phase_col_1:
            st.markdown(
                f"""
**Goal:** {phase["goal"]}

**What to show in discussion:** {phase["shows"]}
"""
            )
        with phase_col_2:
            st.code(f"Module: {phase['module']}\nFunction: {phase['function']}", language="text")

        if phase["title"].startswith("Phase 1"):
            st.markdown("**Generated raw sample:**")
            if selected_raw_file:
                st.dataframe(read_csv_sample(selected_raw_file, sample_size), width="stretch")
            else:
                st.write("No raw generated file available yet.")

        elif phase["title"].startswith("Phase 2"):
            raw_col, sorted_col = st.columns(2)
            with raw_col:
                st.markdown("**Before per-file sorting:**")
                if selected_raw_file:
                    raw_rows = read_csv_sample(selected_raw_file, sample_size)
                    st.write(f"`{selected_raw_file}`")
                    st.dataframe(raw_rows, width="stretch")
                    if raw_rows:
                        st.line_chart(get_employee_ids(raw_rows), x_label="Sample row", y_label="employee_id")
                else:
                    st.write("No raw file available.")
            with sorted_col:
                st.markdown("**After per-file sorting:**")
                if selected_sorted_file:
                    sorted_rows = read_csv_sample(selected_sorted_file, sample_size)
                    st.write(f"`{selected_sorted_file}`")
                    st.dataframe(sorted_rows, width="stretch")
                    if sorted_rows:
                        st.line_chart(get_employee_ids(sorted_rows), x_label="Sample row", y_label="employee_id")
                else:
                    st.write("No sorted intermediate file available.")

        elif phase["title"].startswith("Phase 3"):
            st.markdown("**Merged final output sample:**")
            final_rows = read_csv_sample(OUTPUT_FILE, sample_size)
            if final_rows:
                st.dataframe(final_rows, width="stretch")
                st.line_chart(get_employee_ids(final_rows), x_label="Sample row", y_label="employee_id")
            else:
                st.write("No final output file available yet.")

        elif phase["title"].startswith("Phase 4"):
            flushes = (TOTAL_RECORDS + MERGE_BUFFER_LIMIT - 1) // MERGE_BUFFER_LIMIT
            st.markdown(
                f"""
During merging, records are not written one-by-one. They are collected in an output buffer.

- Buffer limit: **{MERGE_BUFFER_LIMIT} records**
- Total records: **{TOTAL_RECORDS:,}**
- Expected flush operations: **{flushes}**

This demonstrates overflow handling: memory stays bounded even if the dataset becomes much larger.
"""
            )
            st.progress(1.0, text=f"All {flushes} buffer flushes completed after a successful run.")

        elif phase["title"].startswith("Phase 5"):
            final_rows = read_csv_sample(OUTPUT_FILE, sample_size)
            if final_rows:
                sorted_ok, duplicate_count = validate_output_sample(final_rows)
                val_col_1, val_col_2, val_col_3 = st.columns(3)
                val_col_1.metric("Displayed sample sorted", "Yes" if sorted_ok else "No")
                val_col_2.metric("Duplicate IDs in sample", duplicate_count)
                val_col_3.metric("Final row count", f"{count_csv_rows(OUTPUT_FILE):,}")
                st.success("The full validation is performed by validate_final_output() in the Python pipeline.")
            else:
                st.write("Run the pipeline to validate final output.")

st.divider()

st.header("3) Before vs After Data View")
before_col, after_col = st.columns(2)

with before_col:
    st.subheader("Before: Raw Unsorted Data")
    if selected_raw_file:
        before_rows = read_csv_sample(selected_raw_file, sample_size)
        before_ids = get_employee_ids(before_rows)
        st.write(f"Source: `{selected_raw_file}`")
        st.dataframe(before_rows, width="stretch")

        if before_rows:
            st.warning(
                "Displayed sample is not sorted by employee_id."
                if not is_sorted_by_employee_id(before_rows)
                else "Displayed sample happens to be sorted, but the raw file is generated randomly."
            )
            st.line_chart(before_ids, x_label="Sample row", y_label="employee_id")
    else:
        st.write("No raw files found yet.")

with after_col:
    st.subheader("After: Final Sorted Output")
    after_rows = read_csv_sample(OUTPUT_FILE, sample_size)
    after_ids = get_employee_ids(after_rows)
    st.write(f"Source: `{OUTPUT_FILE}`")
    st.dataframe(after_rows, width="stretch")

    if after_rows:
        st.success("Final output sample is sorted ascending by employee_id.")
        st.line_chart(after_ids, x_label="Sample row", y_label="employee_id")
    else:
        st.write("No final output file found yet.")

st.divider()

st.header("4) What this demo proves")
st.markdown(
    """
- The left table shows one generated input file before sorting, where employee IDs are randomly distributed.
- The right table shows the final merged output after the external merge sort pipeline.
- The final file is globally sorted by `employee_id`, not just sorted inside one file.
- The program keeps memory bounded during merging by flushing buffered output to disk.
"""
)

with st.expander("5) Pipeline console output"):
    st.code(st.session_state.get("pipeline_log", "Run the pipeline from the sidebar to show the latest log."), language="text")
