"""
priority_analysis.py
Question: Are High-priority RFIs answered faster than Medium- and Low-priority RFIs?

Choices used:
  - All durations are CALENDAR days (weekends and holidays count).
  - Void RFIs (withdrawn or duplicate) are left out.
  - Response time = date_answered - date_submitted, for CLOSED RFIs only,
    because only Closed RFIs have an answer date.
  - "On time" = answered on or before date_required (the due date).
  - Open RFIs are counted separately so the reader knows who is still waiting.

rfi_log.csv is only READ, never changed. Results are saved to outputs/.
"""

from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")            # draw the chart straight to a file (no pop-up window)
import matplotlib.pyplot as plt

# --- Settings ---
DATA_FILE = Path("rfi_log.csv")
OUTPUT_DIR = Path("outputs")
PRIORITY_ORDER = ["High", "Medium", "Low"]          # most urgent first
ALLOWED_DAYS = {"High": 3, "Medium": 7, "Low": 10}  # response windows from README.md

OUTPUT_DIR.mkdir(exist_ok=True)

# --- Step 1: Load the data and drop Void RFIs ---
# parse_dates turns the date text into real dates so we can subtract them.
df = pd.read_csv(DATA_FILE,
                 parse_dates=["date_submitted", "date_required", "date_answered"])
total_rows = len(df)
void_count = (df["status"] == "Void").sum()
df = df[df["status"] != "Void"].copy()     # keep everything that is NOT Void
print(f"Loaded {total_rows} RFIs; left out {void_count} Void RFIs; analyzing {len(df)}.\n")

# --- Step 2: Keep Closed RFIs and work out each one's response time ---
closed = df[df["status"] == "Closed"].copy()
# Subtracting two dates gives a time span; .dt.days turns it into whole days.
closed["response_days"] = (closed["date_answered"] - closed["date_submitted"]).dt.days
# True if the answer came back on or before the due date.
closed["on_time"] = closed["date_answered"] <= closed["date_required"]

# --- Step 3: Summarize by priority ---
table = (closed.groupby("priority")
               .agg(closed_rfis=("response_days", "count"),     # how many Closed RFIs
                    average_days=("response_days", "mean"),     # the ordinary average
                    median_days=("response_days", "median"),    # middle value
                    fastest_days=("response_days", "min"),
                    slowest_days=("response_days", "max"),
                    pct_on_time=("on_time", "mean")))           # share answered by due date
table["pct_on_time"] = table["pct_on_time"] * 100               # 0.85 -> 85
# Add the allowed response window and how many are still Open, for context.
table["allowed_days"] = pd.Series(ALLOWED_DAYS)
table["open_rfis"] = df[df["status"] == "Open"].groupby("priority").size()
table["open_rfis"] = table["open_rfis"].fillna(0).astype(int)
# Put the rows in High -> Medium -> Low order and round to one decimal.
table = table.reindex(PRIORITY_ORDER).round(1).reset_index()
table = table[["priority", "closed_rfis", "average_days", "median_days",
               "fastest_days", "slowest_days", "allowed_days", "pct_on_time",
               "open_rfis"]]

table.to_csv(OUTPUT_DIR / "response_time_by_priority.csv", index=False)
print("Response time by priority (Closed RFIs, calendar days)")
print(table.to_string(index=False))

# --- Step 4: Bar chart of average response time, with the allowed window marked ---
fig, ax = plt.subplots(figsize=(7, 4.5))
x = range(len(table))
bars = ax.bar(x, table["average_days"], width=0.55, color="#257de0", zorder=2)

for i, row in table.iterrows():
    # Write the average on top of each bar.
    ax.text(i, row["average_days"] + 0.25, f"{row['average_days']:.1f} days",
            ha="center", va="bottom", fontsize=11, color="#191919")
    # Draw a dark dashed line across the bar at the allowed number of days.
    ax.hlines(row["allowed_days"], i - 0.36, i + 0.36, colors="#191919",
              linestyles="--", linewidth=1.5, zorder=3)
    ax.text(i + 0.38, row["allowed_days"], f"due in {row['allowed_days']}",
            va="center", fontsize=9, color="#666666")

# Axis labels: show priority and the number of RFIs behind each bar.
ax.set_xticks(list(x))
ax.set_xticklabels([f"{p}\n({n} closed RFIs)"
                    for p, n in zip(table["priority"], table["closed_rfis"])])
ax.set_ylabel("Average calendar days to answer", color="#666666")
ax.set_title("Average RFI response time by priority\n"
             "Dashed line = allowed response window",
             fontsize=12, color="#191919", loc="left")
ax.set_ylim(0, max(table["average_days"].max(), table["allowed_days"].max()) * 1.25)
ax.set_xlim(-0.6, len(table) - 0.2)
# Keep the background quiet: light horizontal grid, no top/right borders.
ax.grid(axis="y", color="#e5e5e5", zorder=0)
for side in ["top", "right"]:
    ax.spines[side].set_visible(False)
for side in ["left", "bottom"]:
    ax.spines[side].set_color("#999999")
ax.tick_params(colors="#666666")
fig.tight_layout()
fig.savefig(OUTPUT_DIR / "avg_response_by_priority.png", dpi=150)
print("\nSaved outputs/response_time_by_priority.csv and "
      "outputs/avg_response_by_priority.png")
