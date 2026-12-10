import pandas as pd, numpy as np, os

D = os.environ.get("WEALDMERE_DATA", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"))

def rd(name, **kw):
    return pd.read_csv(os.path.join(D, name + ".csv"), encoding="utf-8-sig", **kw)

date = rd("dim_date", parse_dates=["date", "month_end_date"], dtype={"year_month": str})
loc = rd("dim_location", parse_dates=["opened_date"])
grade = rd("dim_grade")
job = rd("dim_job")
emp = rd("dim_employee", parse_dates=["hire_date", "termination_date"])
hc = rd("fact_headcount_monthly", parse_dates=["month_end_date"])
rec = rd("fact_recruitment", parse_dates=["opened_date", "filled_date"])
ab = rd("fact_absence", parse_dates=["start_date", "end_date"])
eng = rd("fact_engagement_survey", parse_dates=["wave_close_date"], dtype={"survey_wave": str})

for t in (hc, ab):
    for c in t.columns:
        if t[c].dtype == object and set(t[c].dropna().unique()) <= {"TRUE", "FALSE", True, False}:
            t[c] = t[c].map({"TRUE": True, "FALSE": False, True: True, False: False})
if hc["headcount_flag"].dtype != bool:
    hc["headcount_flag"] = hc["headcount_flag"].astype(str).str.upper().eq("TRUE")

# month -> reset period (month_end_date row in dim_date)
mper = date.drop_duplicates("month_end_date")[["month_end_date", "reset_period", "year_month", "quarter_of_year"]]
mper = date[date["is_month_end"].astype(str).str.upper().eq("TRUE")][["date", "reset_period", "year_month", "quarter_of_year"]].rename(columns={"date": "month_end_date"})

hc = hc.merge(mper, on="month_end_date", how="left")
hc = hc.merge(loc[["location_id", "site_type", "site_name", "region", "store_format"]], on="location_id", how="left")
hc = hc.merge(emp[["employee_id", "termination_date", "leaver_type", "leaver_reason", "gender", "hire_date", "recruitment_source"]], on="employee_id", how="left")
hc["is_leave_row"] = hc["termination_date"].notna() & (hc["month_end_date"] == hc["termination_date"] + pd.offsets.MonthEnd(0))
hc["is_vol_leave"] = hc["is_leave_row"] & hc["leaver_type"].eq("Voluntary")
hc["group"] = hc["site_type"].map({"Store": "Store", "Distribution Centre": "Distribution Centre", "Contact Centre": "Contact Centre", "Head Office": "Head Office"})


def turnover(df):
    """annualised voluntary turnover = vol leaving rows / month-end headcount rows * 12"""
    L = df["is_vol_leave"].sum()
    H = df["headcount_flag"].sum()
    return L / H * 12 if H else np.nan, int(L), int(H)
