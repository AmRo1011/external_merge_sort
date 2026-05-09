import os
import random

from .config import (
    DATA_DIR,
    DEPARTMENTS,
    FIRST_NAMES,
    LAST_NAMES,
    NUM_FILES,
    RANDOM_SEED,
    RECORDS_PER_FILE,
    TOTAL_RECORDS,
)
from .file_io import write_employee_file
from .models import EmployeeRecord


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCTION 1 — generate_random_files
# ═══════════════════════════════════════════════════════════════════════════════
def generate_random_files() -> list[str]:
    """
    Generate NUM_FILES CSV files, each containing RECORDS_PER_FILE rows.

    Employee IDs are unique across ALL files (range 1 … TOTAL_RECORDS),
    shuffled so that each file receives a random, non-contiguous subset.
    This ensures the sort and merge steps are genuinely tested.

    Returns
    -------
    list[str]
        Paths to the generated files.
    """
    os.makedirs(DATA_DIR, exist_ok=True)
    random.seed(RANDOM_SEED)

    # Guarantee global uniqueness: shuffle the full ID space then split
    all_ids = list(range(1, TOTAL_RECORDS + 1))
    random.shuffle(all_ids)

    file_paths: list[str] = []

    for file_index in range(NUM_FILES):
        file_path = os.path.join(DATA_DIR, f"employees_{file_index + 1:02d}.csv")
        id_slice  = all_ids[file_index * RECORDS_PER_FILE:
                            (file_index + 1) * RECORDS_PER_FILE]

        records = [
            EmployeeRecord(
                employee_id=eid,
                last_name=random.choice(LAST_NAMES),
                first_name=random.choice(FIRST_NAMES),
                department=random.choice(DEPARTMENTS),
                salary=round(random.uniform(30_000, 150_000), 2),
            )
            for eid in id_slice
        ]

        write_employee_file(file_path, records)
        file_paths.append(file_path)

    print(f"  Generated {NUM_FILES} files × {RECORDS_PER_FILE} records "
          f"= {TOTAL_RECORDS:,} total records in '{DATA_DIR}/'")
    return file_paths
