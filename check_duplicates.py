"""
check_duplicates.py
Checks the RFI log for three kinds of duplicates:
  1. An RFI number (rfi_id) that appears more than once
  2. Rows that are exact copies of another row (every column identical)
  3. Possible duplicate questions: same subject, submitted within 14 calendar days

The original rfi_log.csv is only READ, never changed. Results go to outputs/.
"""

from pathlib import Path   # helps build file paths that work on any computer
import pandas as pd        # pandas = the library for working with tables

# --- Settings you can change ---
DATA_FILE = Path("rfi_log.csv")
OUTPUT_DIR = Path("outputs")
WINDOW_DAYS = 14   # "within 14 days" = 14 calendar days or fewer between submissions

# Make the outputs folder if it does not exist yet
OUTPUT_DIR.mkdir(exist_ok=True)

# --- Step 0: Load the data ---
# Read the CSV into a "DataFrame" (pandas' name for a table, like an Excel sheet).
df = pd.read_csv(DATA_FILE)
# Turn the date text (e.g. "2025-11-14") into real dates so we can subtract them.
df["date_submitted"] = pd.to_datetime(df["date_submitted"])
print(f"Loaded {len(df)} RFIs from {DATA_FILE}\n")

# --- Check 1: RFI numbers that appear more than once ---
# Strip spaces and use upper case first, so "rfi-001 " would still match "RFI-001".
clean_id = df["rfi_id"].astype(str).str.strip().str.upper()
# duplicated(keep=False) marks EVERY row whose ID shows up more than once.
dup_id_rows = df[clean_id.duplicated(keep=False)].sort_values("rfi_id")
print("CHECK 1 - RFI numbers used more than once")
print(f"  Found {dup_id_rows['rfi_id'].nunique()} repeated RFI numbers "
      f"({len(dup_id_rows)} rows)")
if len(dup_id_rows):
    print(dup_id_rows[["rfi_id", "date_submitted", "subject"]].to_string(index=False))
dup_id_rows.to_csv(OUTPUT_DIR / "dup_check1_repeated_rfi_ids.csv", index=False)

# --- Check 2: Rows that are exact copies ---
# With no columns listed, duplicated() compares every column in the row.
exact_dup_rows = df[df.duplicated(keep=False)]
print("\nCHECK 2 - Rows that are exact copies of another row")
print(f"  Found {len(exact_dup_rows)} rows")
if len(exact_dup_rows):
    print(exact_dup_rows.to_string(index=False))
exact_dup_rows.to_csv(OUTPUT_DIR / "dup_check2_exact_copy_rows.csv", index=False)

# --- Check 3: Same subject, submitted within 14 days ---
# Clean the subject so capitalization and extra spaces do not hide a match.
df["subject_key"] = (df["subject"].str.strip()
                                   .str.lower()
                                   .str.replace(r"\s+", " ", regex=True))

pairs = []  # we will collect one record per suspicious pair here
# groupby splits the table into one small table per subject.
for subject_key, group in df.groupby("subject_key"):
    if len(group) < 2:
        continue  # a subject that appears only once cannot be a duplicate
    group = group.sort_values("date_submitted").reset_index(drop=True)
    # Compare every RFI in the group with every later one.
    for i in range(len(group)):
        for j in range(i + 1, len(group)):
            first, second = group.loc[i], group.loc[j]
            gap = (second["date_submitted"] - first["date_submitted"]).days
            if gap <= WINDOW_DAYS:
                pairs.append({
                    "subject": first["subject"],
                    "first_rfi": first["rfi_id"],
                    "first_date": first["date_submitted"].date(),
                    "first_status": first["status"],
                    "first_submitted_by": first["submitted_by"],
                    "second_rfi": second["rfi_id"],
                    "second_date": second["date_submitted"].date(),
                    "second_status": second["status"],
                    "second_submitted_by": second["submitted_by"],
                    "days_apart": gap,
                    "same_submitter": first["submitted_by"] == second["submitted_by"],
                    # If either RFI is Void, the team likely already caught it.
                    "one_is_void": "Void" in (first["status"], second["status"]),
                })

pairs_df = pd.DataFrame(pairs)
if len(pairs_df):
    pairs_df = pairs_df.sort_values(["first_date", "first_rfi"])
print(f"\nCHECK 3 - Same subject submitted within {WINDOW_DAYS} calendar days")
print(f"  Found {len(pairs_df)} pairs")
if len(pairs_df):
    show = ["first_rfi", "second_rfi", "days_apart", "first_status",
            "second_status", "same_submitter", "subject"]
    print(pairs_df[show].to_string(index=False))
    caught = pairs_df["one_is_void"].sum()
    print(f"\n  {caught} of these pairs already have one RFI marked Void.")
    print(f"  {len(pairs_df) - caught} pairs have NO Void RFI - review these.")
pairs_df.to_csv(OUTPUT_DIR / "dup_check3_same_subject_within_14_days.csv", index=False)

print(f"\nSaved results to the {OUTPUT_DIR}/ folder.")
