import csv

from .models import EmployeeRecord


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCTION 2 — read_employee_file
# ═══════════════════════════════════════════════════════════════════════════════
def read_employee_file(file_path: str) -> list[EmployeeRecord]:
    """
    Read a CSV file and return a list of EmployeeRecord objects.

    Parameters
    ----------
    file_path : str
        Path to an employee CSV file.

    Returns
    -------
    list[EmployeeRecord]
    """
    records: list[EmployeeRecord] = []
    with open(file_path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            records.append(EmployeeRecord.from_row(row))
    return records


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCTION 3 — write_employee_file
# ═══════════════════════════════════════════════════════════════════════════════
def write_employee_file(file_path: str,
                        records: list[EmployeeRecord],
                        append: bool = False) -> None:
    """
    Write a list of EmployeeRecord objects to a CSV file.

    Parameters
    ----------
    file_path : str
        Destination path.
    records   : list[EmployeeRecord]
        Records to write.
    append    : bool
        If True, append rows without re-writing the header (used during
        buffer flushes in the merge phase).
    """
    mode   = "a" if append else "w"
    header = not append  # write header only on fresh files

    with open(file_path, mode, newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        if header:
            writer.writerow(EmployeeRecord.FIELDNAMES)
        for rec in records:
            writer.writerow(rec.to_row())
