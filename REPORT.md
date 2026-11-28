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

## Recommended follow-up

1. Escalate the 12 past-due MEP Engineer RFIs, oldest first.
2. Check whether RFI-124 can be closed by referencing the earlier answered fire riser RFIs.
3. Treat the Owner averages with caution because the sample is small (8 RFIs).
