# Analysis scripts

Python 3.11 or later with pandas (2.x or 3.x), numpy and scipy. Tested on Python 3.13, pandas 3.0, numpy 2.5, scipy 1.18.

    pip install pandas numpy scipy

The scripts read the CSVs in ../data (or the folder in the WEALDMERE_DATA environment variable) and write tables to ./out. Run them from any folder, in this order:

1. a1_reset.py: turnover by period and site group, simple difference in differences, store-by-store change
2. a2_reasons_enps.py: leaving reasons, eNPS by wave, store eNPS vs turnover in the next six months
3. a3_did.py: fixed-effects DiD (site and month effects, headcount weights, SEs clustered by site), placebo, quarterly gaps
4. a4_rest.py: length of service, first-year resignation by source, age bands, recruitment, absence
5. a5_pay.py: pay gap overall and within grade, grade-mix re-weighting of the mean
6. a6_extra.py: leave-one-out, logit with average predicted probabilities, DC shifts, Q1 by year
7. a7_v5.py: regression-to-the-mean check, risk quadrants, threshold robustness
8. a8_check.py: grade-adjusted median gap, eNPS quarters

load.py is shared by all of them. outputs.txt holds the printed output of every script.

## audit folder
audit1.py to audit4.py re-check every number printed in the report, written independently of the analysis scripts. Run audit4.py from inside the audit folder (it runs the others). Each line reads OK or XX with the claimed and recomputed value; audit_output.txt holds the last run (all OK). These are numeric checks in Python against the CSVs; they do not test the Power BI visuals or interactions. plan_values.py prints the plan-page figures for 100%, 75% and 50% credited, recomputed rather than hard-coded.
