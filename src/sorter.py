from .file_io import read_employee_file, write_employee_file


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCTION 4 — sort_individual_files
# ═══════════════════════════════════════════════════════════════════════════════
def sort_individual_files(file_paths: list[str]) -> list[str]:
    """
    Sort each input file in-memory by employee_id (ascending) and write
    the result to a new file with a '_sorted' suffix.

    Python's built-in sort uses Timsort — O(n log n) worst case,
    O(n) best case on nearly-sorted data.

    Parameters
    ----------
    file_paths : list[str]
        Paths to the raw (unsorted) CSV files.

    Returns
    -------
    list[str]
        Paths to the sorted CSV files (same directory, '_sorted' suffix).
    """
    sorted_paths: list[str] = []

    for path in file_paths:
        records = read_employee_file(path)
        records.sort(key=lambda r: r.employee_id)   # in-memory Timsort

        sorted_path = path.replace(".csv", "_sorted.csv")
        write_employee_file(sorted_path, records)
        sorted_paths.append(sorted_path)

    print(f"  Sorted {len(file_paths)} files (Timsort, O(n log n) each)")
    return sorted_paths
