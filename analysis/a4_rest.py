import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from load import *
pd.set_option("display.width", 200)

E = emp.merge(loc[["location_id", "site_type"]], on="location_id", how="left")
E["svc_days"] = (E.termination_date - E.hire_date).dt.days
vol = E[E.leaver_type.eq("Voluntary")]
print("== 2.1 Length of service of voluntary leavers (all leavers in window)")
bins = [-1, 90, 182, 364, 729, 1825, 1e9]
labs = ["<3m", "3-6m", "6-12m", "1-2y", "2-5y", "5y+"]
vol = vol.assign(svc_band=pd.cut(vol.svc_days, bins, labels=labs))
print((vol.svc_band.value_counts(normalize=True).reindex(labs) * 100).round(1).to_dict())
print("share within first year:", round((vol.svc_days < 365).mean() * 100, 1), "% of", len(vol))
for p, (a, b) in {"Pre": ("2024-01-01", "2025-03-31"), "Post": ("2025-07-01", "2026-09-30")}.items():
    v = vol[(vol.termination_date >= a) & (vol.termination_date <= b)]
    for sty in ["Store", None]:
        vv = v if sty is None else v[v.site_type.eq(sty)]
        print(f"  {p} {sty or 'All'}: first-year share {(vv.svc_days<365).mean()*100:.1f}% (n={len(vv)})")

print("== 2.2 First-year resignation by recruitment source, cohort hired 2024-01-01..2025-09-30")
coh = E[(E.hire_date >= "2024-01-01") & (E.hire_date <= "2025-09-30")].copy()
coh["fy_resign"] = coh.leaver_type.eq("Voluntary") & (coh.svc_days < 365)
s = coh.groupby("recruitment_source").agg(hires=("employee_id", "size"), fy=("fy_resign", "sum"))
s["rate"] = s.fy / s.hires * 100
print(s.sort_values("rate").round(1)); print("overall", round(coh.fy_resign.mean() * 100, 1), "n", len(coh))
s.to_csv("out/fy_by_source.csv")
# by source x site type, and pre/post reset hire cohort in stores
coh["st"] = coh.site_type.eq("Store")
print(coh.groupby(["recruitment_source", "st"]).fy_resign.agg(["mean", "size"]).unstack().round(3))
coh["hire_half"] = np.where(coh.hire_date < "2025-04-01", "hired pre-reset", "hired from Apr 2025")
print(coh[coh.st].groupby(["recruitment_source", "hire_half"]).fy_resign.agg(["mean", "size"]).unstack().round(3))
# age at hire composition of sources
print(pd.crosstab(coh.recruitment_source, coh.age_band_at_hire, normalize="index").round(2))

print("== 2.3 Voluntary turnover by age band (monthly age_band), full window and by period")
for per in [None, "Pre-Reset", "Post-Reset"]:
    d = hc if per is None else hc[hc.reset_period.eq(per)]
    r = d.groupby("age_band").apply(lambda x: turnover(x)[0] * 100)
    print(per or "All", r.round(1).to_dict())
print("store only all:", hc[hc.site_type.eq("Store")].groupby("age_band").apply(lambda x: turnover(x)[0] * 100).round(1).to_dict())
print("company:", round(turnover(hc)[0] * 100, 1))

print("== 3 Recruitment")
R = rec.merge(job[["job_id", "job_family"]], on="job_id")
f = R[R.status.isin(["Filled", "Offer Accepted"])]
print(f.groupby("job_family").days_to_fill.agg(["median", "mean", "size"]).sort_values("median"))
print("company median", f.days_to_fill.median())
fx = f[f.recruitment_source.ne("Internal")]
print("external by family median", fx.groupby("job_family").days_to_fill.median().sort_values().to_dict())
o = R[R.recruitment_source.ne("Internal")].groupby("recruitment_source").agg(offers=("offers", "sum"), acc=("offers_accepted", "sum"), reqs=("requisition_id", "size"), apps=("applications", "sum"), ttf=("days_to_fill", "median"))
o["acc_rate"] = o.acc / o.offers * 100
print(o.sort_values("acc_rate").round(1))
print("status", R.status.value_counts().to_dict())
print(R.groupby("recruitment_source").days_to_fill.median())
o.to_csv("out/offer_acc.csv")

print("== 4 Absence")
A = ab.merge(loc[["location_id", "site_type", "site_name"]], on="location_id")
A["q"] = A.start_date.dt.quarter
den = hc.copy(); den["q"] = den.month_end_date.dt.quarter
comp = A.working_days_lost.sum() / den.available_working_days.sum() * 100
print("company rate", round(comp, 2))
a1 = A.groupby("site_type").working_days_lost.sum() / den.groupby("site_type").available_working_days.sum() * 100
print("site type", a1.round(2).to_dict())
a2 = A.groupby("shift").working_days_lost.sum() / den.groupby("shift").available_working_days.sum() * 100
print("shift", a2.round(2).to_dict())
a3 = A.groupby("q").working_days_lost.sum() / den.groupby("q").available_working_days.sum() * 100
print("quarter", a3.round(2).to_dict())
# DC day vs night
dc = A[A.site_type.eq("Distribution Centre")]; dd = den[den.site_type.eq("Distribution Centre")]
print("DC by shift", (dc.groupby("shift").working_days_lost.sum() / dd.groupby("shift").available_working_days.sum() * 100).round(2).to_dict())
print("reasons share of days", (A.groupby("absence_reason").working_days_lost.sum() / A.working_days_lost.sum() * 100).round(1).sort_values().to_dict())
print("long-term share of days", round(A[A.is_long_term.astype(str).str.upper().eq("TRUE")].working_days_lost.sum() / A.working_days_lost.sum() * 100, 1))
# Q4/Q1 note: data window has Q1-Q3 three times, Q4 twice
yrs = A.groupby(["q"]).start_date.apply(lambda s: sorted(s.dt.year.unique()))
print(yrs.to_dict())
# store absence pre/post reset
for per in ["Pre-Reset", "Post-Reset"]:
    dl = A.merge(date[["date", "reset_period"]], left_on="start_date", right_on="date")
    x = dl[dl.reset_period.eq(per)].groupby("site_type").working_days_lost.sum() / den[den.reset_period.eq(per)].groupby("site_type").available_working_days.sum() * 100
    print("absence", per, x.round(2).to_dict())
# reason x quarter
print((A.pivot_table(index="absence_reason", columns="q", values="working_days_lost", aggfunc="sum") / den.groupby("q").available_working_days.sum() * 100).round(2))
