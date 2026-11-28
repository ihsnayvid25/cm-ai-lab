"""
rfi_analysis.py
Answers three questions about the RFI log:
  1. How many days do RFIs take to get answered, by discipline and by assignee?
  2. Which Open RFIs are past due as of the data export date (2026-10-30)?
  3. How many RFIs were submitted each month?

Choices used (agreed before writing this script):
  - All durations are CALENDAR days (weekends and holidays count).
  - Void RFIs (withdrawn or duplicate) are left out of EVERY measure.
  - Answer time uses Closed RFIs only, because only they have an answer date.
  - "Past due" means the due date is BEFORE 2026-10-30. An RFI due on
    2026-10-30 still had that day to be answered, so it is not past due.

rfi_log.csv is only READ, never changed. All results are saved to outputs/.
"""

from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")            # draw charts straight to a file (no pop-up window)
import matplotlib.pyplot as plt

# --- Settings ---
DATA_FILE = Path("rfi_log.csv")
OUTPUT_DIR = Path("outputs")
AS_OF = pd.Timestamp("2026-10-30")   # data export date from README.md (NOT today's date)

OUTPUT_DIR.mkdir(exist_ok=True)

# --- Step 0: Load the data and drop Void RFIs ---
# parse_dates turns the date text into real dates so we can subtract them.
df = pd.read_csv(DATA_FILE,
                 parse_dates=["date_submitted", "date_required", "date_answered"])
total_rows = len(df)
void_count = (df["status"] == "Void").sum()
df = df[df["status"] != "Void"].copy()     # keep everything that is NOT Void
print(f"Loaded {total_rows} RFIs; left out {void_count} Void RFIs; "
      f"analyzing {len(df)}.\n")


# =====================================================================
# QUESTION 1: How long do RFIs take to get answered?
# =====================================================================
# Only Closed RFIs have a date_answered, so only they can be measured.
closed = df[df["status"] == "Closed"].copy()
# Subtracting two dates gives a time span; .dt.days turns it into whole days.
closed["days_to_answer"] = (closed["date_answered"] - closed["date_submitted"]).dt.days


def turnaround_table(data, group_col):
    """Summarize days_to_answer for each value in group_col (e.g. each discipline)."""
    table = (data.groupby(group_col)["days_to_answer"]
                 .agg(rfi_count="count",       # how many RFIs in the group
                      average_days="mean",     # the ordinary average
                      median_days="median",    # the middle value (less affected by outliers)
                      fastest_days="min",
                      slowest_days="max")
                 .round(1)                     # one decimal place is plenty
                 .sort_values("average_days", ascending=False)  # slowest group first
                 .reset_index())
    return table


by_discipline = turnaround_table(closed, "discipline")
by_assignee = turnaround_table(closed, "assigned_to")
by_discipline.to_csv(OUTPUT_DIR / "days_to_answer_by_discipline.csv", index=False)
by_assignee.to_csv(OUTPUT_DIR / "days_to_answer_by_assignee.csv", index=False)

overall_avg = closed["days_to_answer"].mean()
overall_median = closed["days_to_answer"].median()
print("QUESTION 1 - Days to answer (Closed RFIs, calendar days)")
print(f"  All {len(closed)} Closed RFIs: average {overall_avg:.1f} days, "
      f"median {overall_median:.0f} days\n")
print("  By discipline:")
print(by_discipline.to_string(index=False))
print("\n  By who it is assigned to:")
print(by_assignee.to_string(index=False))

# Open RFIs are not in the averages above, so show how long they have waited so far.
open_rfis = df[df["status"] == "Open"].copy()
open_rfis["days_waiting"] = (AS_OF - open_rfis["date_submitted"]).dt.days
open_rfis = open_rfis.sort_values("days_waiting", ascending=False)
open_rfis[["rfi_id", "date_submitted", "discipline", "subject", "assigned_to",
           "priority", "date_required", "days_waiting"]].to_csv(
    OUTPUT_DIR / "open_rfis_days_waiting.csv", index=False)
print(f"\n  Not in the averages: {len(open_rfis)} Open RFIs, waiting "
      f"{open_rfis['days_waiting'].min()} to {open_rfis['days_waiting'].max()} days "
      f"so far (median {open_rfis['days_waiting'].median():.0f}).")

# --- Chart: average days to answer by discipline ---
# Horizontal bars so long discipline names are easy to read.
chart_data = by_discipline.sort_values("average_days")   # smallest at bottom, largest on top
fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
bars = ax.barh(chart_data["discipline"], chart_data["average_days"],
               color="#257de0", height=0.6)
# Write the value and RFI count at the end of each bar (the chart is a static image,
# so the labels stand in for hovering).
for bar, avg, n in zip(bars, chart_data["average_days"], chart_data["rfi_count"]):
    ax.text(bar.get_width() + 0.15, bar.get_y() + bar.get_height() / 2,
            f"{avg:.1f} days  (n={n})", va="center", fontsize=9, color="#191919",
            # white box behind the text so the dashed line below does not cross it
            bbox=dict(facecolor="white", edgecolor="none", pad=1), zorder=3)
# Dashed reference line at the project-wide average, labeled in the empty
# strip below the bottom bar so it does not collide with the title or bar labels.
ax.axvline(overall_avg, color="#666666", linestyle="--", linewidth=1, zorder=2)
ax.set_ylim(-1.1, len(chart_data) - 0.5)
ax.text(overall_avg + 0.15, -0.8, f"average of all RFIs: {overall_avg:.1f} days",
        color="#666666", fontsize=8, va="center")
ax.set_title("Average calendar days to answer an RFI, by discipline",
             loc="left", fontsize=11, color="#191919")
ax.set_xlabel("Calendar days from submission to answer (Closed RFIs only)",
              fontsize=9, color="#666666")
ax.set_xlim(0, chart_data["average_days"].max() * 1.35)   # room for the labels
# Keep the background quiet: light vertical grid, no box around the plot.
ax.grid(axis="x", color="#e6e6e6", linewidth=0.8)
ax.set_axisbelow(True)
for side in ["top", "right", "left"]:
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color("#cccccc")
ax.tick_params(colors="#666666", labelsize=9, length=0)
plt.tight_layout()
fig.savefig(OUTPUT_DIR / "avg_days_by_discipline.png", facecolor="white")
plt.close(fig)


# =====================================================================
# QUESTION 2: Which Open RFIs are past due as of 2026-10-30?
# =====================================================================
past_due = open_rfis[open_rfis["date_required"] < AS_OF].copy()
past_due["days_past_due"] = (AS_OF - past_due["date_required"]).dt.days
past_due = past_due.sort_values("days_past_due", ascending=False)
past_due_cols = ["rfi_id", "subject", "discipline", "assigned_to", "priority",
                 "date_submitted", "date_required", "days_past_due", "cost_impact",
                 "schedule_impact_days"]
past_due[past_due_cols].to_csv(OUTPUT_DIR / "past_due_open_rfis.csv", index=False)

print(f"\nQUESTION 2 - Open RFIs past due as of {AS_OF.date()}")
print(f"  {len(past_due)} of {len(open_rfis)} Open RFIs are past due.")
print(past_due[["rfi_id", "assigned_to", "priority", "date_required",
                "days_past_due", "subject"]].to_string(index=False))
print("\n  Past-due count by assignee:")
print(past_due["assigned_to"].value_counts().to_string())


# =====================================================================
# QUESTION 3: How many RFIs were submitted each month?
# =====================================================================
# to_period("M") turns each date into its month, e.g. 2026-03.
df["month"] = df["date_submitted"].dt.to_period("M")
all_months = pd.period_range(df["month"].min(), AS_OF.to_period("M"), freq="M")
# value_counts counts RFIs per month; reindex adds any month with zero RFIs.
monthly = (df["month"].value_counts()
             .reindex(all_months, fill_value=0)
             .rename_axis("month")
             .reset_index(name="rfis_submitted"))
# Flag months that are not complete in the data.
first_day = df["date_submitted"].min()
monthly["note"] = ""
monthly.loc[monthly["month"] == first_day.to_period("M"), "note"] = \
    f"partial: first RFI dated {first_day.date()}"
monthly.loc[monthly["month"] == AS_OF.to_period("M"), "note"] = \
    f"partial: data exported {AS_OF.date()}"
monthly["month"] = monthly["month"].astype(str)
monthly.to_csv(OUTPUT_DIR / "rfis_submitted_per_month.csv", index=False)

print("\nQUESTION 3 - RFIs submitted per month (Void RFIs left out)")
print(monthly.to_string(index=False))
print(f"  Total: {monthly['rfis_submitted'].sum()}  |  "
      f"Average per month: {monthly['rfis_submitted'].mean():.1f}")

print(f"\nSaved tables and chart to {OUTPUT_DIR}/")
