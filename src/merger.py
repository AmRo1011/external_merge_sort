import csv
import heapq
import os

from .config import MERGE_BUFFER_LIMIT
from .file_io import write_employee_file
from .models import EmployeeRecord


# ═══════════════════════════════════════════════════════════════════════════════
# FUNCTION 5 — multi_way_merge
# ═══════════════════════════════════════════════════════════════════════════════
def multi_way_merge(sorted_paths: list[str], output_path: str) -> None:
    """
    Merge K sorted CSV files into one sorted output file using a min-heap.

    Memory model
    ------------
    At any moment, the heap holds at most K=16 EmployeeRecord objects —
    one per input file.  Merged records accumulate in `output_buffer`.
    When the buffer reaches MERGE_BUFFER_LIMIT, it is flushed to disk
    (appended to output_path), clearing memory.  This prevents memory
    overflow even when K or TOTAL_RECORDS is much larger.

    Algorithm (k-way merge with min-heap)
    --------------------------------------
      1. Open all K sorted files and push the first record from each
         onto the heap.  Heap entries are (EmployeeRecord, file_index).
      2. Pop the smallest record, append it to the output buffer.
         If the originating file has more records, push the next one.
      3. When the buffer is full, flush to disk (append mode).
      4. Repeat until the heap is empty.
      5. Flush any remaining buffer contents.

    Time complexity: O(N log K)

    Parameters
    ----------
    sorted_paths : list[str]
        Paths to K sorted input files.
    output_path  : str
        Destination for the merged output.
    """
    # Remove stale output if re-running
    if os.path.exists(output_path):
        os.remove(output_path)

    # Open all input files and create CSV readers
    file_handles = [open(p, newline="", encoding="utf-8") for p in sorted_paths]
    readers      = [csv.DictReader(fh) for fh in file_handles]

    heap: list[tuple[EmployeeRecord, int]] = []

    # Seed the heap with the first record from each file
    for idx, reader in enumerate(readers):
        row = next(reader, None)
        if row:
            heapq.heappush(heap, (EmployeeRecord.from_row(row), idx))

    output_buffer: list[EmployeeRecord] = []
    first_flush    = True   # controls whether the header is written
    total_written  = 0
    flush_count    = 0

    def flush_buffer() -> None:
        """Write the current output buffer to disk and clear it."""
        nonlocal first_flush, total_written, flush_count
        if not output_buffer:
            return
        write_employee_file(output_path, output_buffer, append=(not first_flush))
        total_written += len(output_buffer)
        flush_count   += 1
        first_flush    = False
        output_buffer.clear()

    # Main merge loop
    while heap:
        record, file_idx = heapq.heappop(heap)
        output_buffer.append(record)

        # Overflow check — flush when buffer is full
        if len(output_buffer) >= MERGE_BUFFER_LIMIT:
            flush_buffer()

        # Advance the exhausted file's reader
        next_row = next(readers[file_idx], None)
        if next_row:
            heapq.heappush(heap, (EmployeeRecord.from_row(next_row), file_idx))

    # Final flush for any remaining records
    flush_buffer()

    # Close all input file handles
    for fh in file_handles:
        fh.close()

    print(f"  Merged {len(sorted_paths)} sorted files → '{output_path}'")
    print(f"  Total records written : {total_written:,}")
    print(f"  Buffer flushes        : {flush_count} "
          f"(buffer limit = {MERGE_BUFFER_LIMIT} records)")
