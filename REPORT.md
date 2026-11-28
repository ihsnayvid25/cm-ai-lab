# RFI Log Analysis: Canyon View Medical Office Building

**Data as of:** October 30, 2026 (export date)
**Script:** `rfi_analysis.py` · **Tables:** `outputs/`

## How this was measured

- **Calendar days** throughout (weekends and holidays count).
- **Void RFIs are left out of every number** (12 of 250), leaving 238 RFIs.
- **Days to answer** = date answered − date submitted, for the 221 Closed RFIs. Open RFIs have no answer date yet, so they are reported separately.
- **Past due** = an Open RFI whose due date is *before* October 30, 2026.

## Key findings

### 1. How long RFIs take to answer

A typical RFI is answered in **6 days** (median), and the **average is 8.4 days**. The average is higher because a few RFIs took much longer, up to 42 days.

![Average calendar days to answer an RFI, by discipline](outputs/avg_days_by_discipline.png)

- **MEP disciplines are slowest.** Fire Protection (11.3 days), Mechanical (10.7), Electrical (9.6) and Plumbing (9.4) all run above the project average. Structural is fastest at 5.2 days.
- **By who answers:** the MEP Engineer averages **10.2 days** across 93 RFIs, which is the largest workload and the slowest of the design consultants. The Structural Engineer averages 5.0 days.
- **Owner RFIs take longest (17.2 days average, 11 median)**, but this is only 8 RFIs, and one 42-day RFI pulls the average up.
- **Note on bias:** these averages leave out the 17 Open RFIs. Those RFIs have been waiting a median of 107 days. The true response time is worse than the averages suggest.

Full tables: `outputs/days_to_answer_by_discipline.csv`, `outputs/days_to_answer_by_assignee.csv`.

### 2. Open RFIs past due

**13 of the 17 Open RFIs are past due. 12 of those 13 are assigned to the MEP Engineer.**

| RFI | Subject | Assigned to | Due | Days past due |
|---|---|---|---|---|
| RFI-079 | Light fixture type missing in Room 213 | MEP Engineer | 2026-04-02 | 211 |
| RFI-093 | RTU-2 curb dimension mismatch | MEP Engineer | 2026-04-23 | 190 |
| RFI-124 | Fire riser room clearance | MEP Engineer | 2026-05-20 | 163 |
| RFI-122 | Smoke damper access at corridor Level 2 | MEP Engineer | 2026-05-22 | 161 |
| RFI-139 | VAV box access clearance in Room 425 | MEP Engineer | 2026-06-03 | 149 |
| RFI-145 | Condensate drain routing at Level 2 | MEP Engineer | 2026-06-11 | 141 |
| RFI-155 | Exhaust fan EF-1 location | MEP Engineer | 2026-06-22 | 130 |
| RFI-158 | Sink rough-in height in Room 336 | MEP Engineer | 2026-07-02 | 120 |
| RFI-176 | RTU-12 curb dimension mismatch | MEP Engineer | 2026-07-22 | 100 |
| RFI-224 | Receptacle heights in Exam 312 | MEP Engineer | 2026-09-24 | 36 |
| RFI-233 | Receptacle heights in Exam 118 | MEP Engineer | 2026-10-09 | 21 |
| RFI-243 | Receptacle heights in Exam 104 | MEP Engineer | 2026-10-29 | 1 |
| RFI-248 | Window sill height in Room 334 | Architect | 2026-10-29 | 1 |

Nine of these have been overdue for more than three months. RFI-124 (fire riser room clearance) is also in the possible-duplicate group found earlier (RFI-104, 110, 118, 124). The same question may have been answered already under one of the earlier, closed RFIs.

Full list with cost and schedule impact: `outputs/past_due_open_rfis.csv`.

### 3. RFIs submitted per month

| Month | RFIs | | Month | RFIs |
|---|---|---|---|---|
| Nov 2025* | 5 | | May 2026 | **32** |
| Dec 2025 | 17 | | Jun 2026 | 24 |
| Jan 2026 | 18 | | Jul 2026 | 19 |
| Feb 2026 | 13 | | Aug 2026 | 25 |
| Mar 2026 | 24 | | Sep 2026 | 18 |
| Apr 2026 | 24 | | Oct 2026* | 19 |

\*Partial months: the first RFI is dated Nov 14, 2025, and the data ends Oct 30, 2026.

- **238 RFIs in total, about 20 per month.** Over the 10 full months the average is 21.4.
- **The peak was May 2026 (32 RFIs).** That peak overlaps with when the nine longest-overdue MEP RFIs were submitted (March–July).

Full table: `outputs/rfis_submitted_per_month.csv`.

### 4. Are High-priority RFIs answered faster?

*Script:* `priority_analysis.py` · *Calendar days, Void RFIs left out, Closed RFIs only (221).*

**Yes, High-priority RFIs are answered faster. But they still miss their 3-day deadline most of the time.**

| Priority | Closed RFIs | Average days | Median days | Allowed days | Answered on time | Still Open |
|---|---|---|---|---|---|---|
| High | 61 | **5.4** | 5 | 3 | 25% | 1 |
| Medium | 120 | **9.0** | 7 | 7 | 53% | 11 |
| Low | 40 | **11.1** | 9.5 | 10 | 60% | 5 |

![Average calendar days to answer an RFI, by priority](outputs/avg_response_by_priority.png)

- **The design team does put High-priority RFIs first.** On average, High RFIs are answered in 5.4 days. Medium RFIs take 9.0 days and Low RFIs take 11.1 days, so a High RFI comes back about 3.6 days sooner than a Medium one and about 5.7 days sooner than a Low one.
- **Being faster is not the same as being on time.** High RFIs are due in 3 days, but only 15 of 61 (25%) were answered by their due date. That is the *worst* on-time rate of the three levels. Medium (53%) and Low (60%) are late less often because they allow more time.
- **Every level averages over its allowed time.** High runs about 2.4 days over its window, Medium 2.0 days, and Low 1.1 days.
- **Why it matters in the field:** High priority usually means work is stopped or about to stop. A typical High RFI waits 5 days instead of 3, so crews in that area wait about 2 extra days for direction. Those are the questions most likely to hold up the critical path and cut field productivity.
- **Caveat:** these averages leave out the 17 Open RFIs (1 High, 11 Medium, 5 Low). Most of those are long overdue (see Section 2), so the real Medium and Low averages are worse than shown here.

Full table: `outputs/response_time_by_priority.csv`.

## Recommended follow-up

1. Escalate the 12 past-due MEP Engineer RFIs, oldest first.
2. Check whether RFI-124 can be closed by referencing the earlier answered fire riser RFIs.
3. Treat the Owner averages with caution because the sample is small (8 RFIs).
4. Raise the 3-day High-priority turnaround with the design team, since only 25% of High RFIs meet it. Options: a weekly RFI call, or agreeing to a 5-day window that is realistic and enforcing it.
