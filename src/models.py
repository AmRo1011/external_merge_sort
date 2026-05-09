import time
from dataclasses import dataclass


# ── Data structure ────────────────────────────────────────────────────────────
@dataclass
class EmployeeRecord:
    """
    Represents a single employee.

    Fields
    ------
    employee_id : int   — unique identifier (1 … 16,000), sort key
    last_name   : str   — family name
    first_name  : str   — given name
    department  : str   — organisational unit
    salary      : float — annual salary in USD
    """
    employee_id: int
    last_name:   str
    first_name:  str
    department:  str
    salary:      float

    # ── CSV helpers ──────────────────────────────────────────────────────────
    FIELDNAMES = ["employee_id", "last_name", "first_name", "department", "salary"]

    def to_row(self) -> list:
        return [self.employee_id, self.last_name,
                self.first_name, self.department, f"{self.salary:.2f}"]

    @classmethod
    def from_row(cls, row: dict) -> "EmployeeRecord":
        return cls(
            employee_id=int(row["employee_id"]),
            last_name=row["last_name"],
            first_name=row["first_name"],
            department=row["department"],
            salary=float(row["salary"]),
        )

    # ── Comparison is by employee_id only (used by heapq) ───────────────────
    def __lt__(self, other: "EmployeeRecord") -> bool:
        return self.employee_id < other.employee_id

    def __eq__(self, other: "EmployeeRecord") -> bool:
        return self.employee_id == other.employee_id


# ── Timing decorator / context manager ───────────────────────────────────────
class Timer:
    """Simple wall-clock timer that stores its result for later reporting."""
    results: dict[str, float] = {}

    def __init__(self, label: str):
        self.label = label

    def __enter__(self):
        self._start = time.perf_counter()
        return self

    def __exit__(self, *_):
        elapsed = time.perf_counter() - self._start
        Timer.results[self.label] = elapsed
        print(f"  ✓ {self.label:<35} {elapsed:>7.4f}s")
