# ── Configuration ────────────────────────────────────────────────────────────
NUM_FILES          = 16           # number of input files
RECORDS_PER_FILE   = 1_000        # records in each input file
TOTAL_RECORDS      = NUM_FILES * RECORDS_PER_FILE   # 16,000

DATA_DIR           = "employee_data"       # folder for raw + sorted files
OUTPUT_FILE        = "employees_sorted.csv"

# Overflow / buffer control: sorted records are batched in memory and
# flushed to disk once this limit is reached.  Keep well below RAM limits.
MERGE_BUFFER_LIMIT = 500          # records held in memory before flush

# Reproducible random data (remove or change for different runs)
RANDOM_SEED        = 42

# Sample data pools used by the generator
DEPARTMENTS = [
    "Engineering", "Marketing", "Finance", "Human Resources",
    "Operations", "Legal", "Sales", "Research & Development",
    "Customer Support", "IT Infrastructure",
]
FIRST_NAMES = [
    "Ahmed", "Mohamed", "Sara", "Fatima", "Ali", "Omar", "Nour",
    "Youssef", "Laila", "Hassan", "Amira", "Khaled", "Rana", "Tarek",
    "Dina", "Mariam", "Kareem", "Hana", "Sherif", "Yasmin",
]
LAST_NAMES = [
    "Hassan", "Ibrahim", "Mahmoud", "Ali", "Ahmed", "Mostafa",
    "Kamel", "Nasser", "Fathi", "Saleh", "Osman", "Abdel-Rahman",
    "Zaki", "Gad", "Saad", "Mansour", "Younis", "Badr", "Saber", "Rizk",
]
