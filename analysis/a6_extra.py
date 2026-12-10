import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from load import *
from scipy.optimize import minimize
pd.set_option("display.width", 200)
# 1 leave-one-out comparison sites
ctrl_sites = loc[loc.site_type.isin(["Distribution Centre", "Contact Centre"])][["location_id", "site_name", "site_type"]]
st = hc.site_type.eq("Store")
s_pre = turnover(hc[st & hc.reset_period.eq("Pre-Reset")])[0]; s_post = turnover(hc[st & hc.reset_period.eq("Post-Reset")])[0]
for _, r in ctrl_sites.iterrows():
    m = hc.location_id.isin(ctrl_sites.location_id) & hc.location_id.ne(r.location_id)
    c_pre = turnover(hc[m & hc.reset_period.eq("Pre-Reset")])[0]; c_post = turnover(hc[m & hc.reset_period.eq("Post-Reset")])[0]
    print("drop", r.site_name, r.site_type, "DiD", round(((s_post - s_pre) - (c_post - c_pre)) * 100, 1))
# annual store leavers
pre = hc[st & hc.reset_period.eq("Pre-Reset")].is_vol_leave.sum() / 15 * 12; post = hc[st & hc.reset_period.eq("Post-Reset")].is_vol_leave.sum() / 15 * 12
print("store vol leavers per year pre/post", round(pre), round(post))
# store categories
sp = pd.read_csv("out/store_change.csv")
print("improved >2", (sp.chg < -2).sum(), "flat/worse", (sp.chg >= -2).sum())
# 2 logit first-year resignation by source with controls
E = emp.merge(loc[["location_id", "site_type"]], on="location_id").merge(job[["job_id", "job_family"]], on="job_id")
E["svc"] = (E.termination_date - E.hire_date).dt.days
c = E[(E.hire_date >= "2024-01-01") & (E.hire_date <= "2025-09-30")].copy()
c["y"] = (c.leaver_type.eq("Voluntary") & (c.svc < 365)).astype(float)
c["half"] = np.where(c.hire_date < "2025-04-01", "pre", "post")
X = pd.get_dummies(c[["recruitment_source", "age_band_at_hire", "job_family", "site_type", "half", "contract_type"]], drop_first=False).astype(float)
base_drop = ["recruitment_source_Job Board", "age_band_at_hire_25-34", "job_family_Store Operations", "site_type_Store", "half_pre", "contract_type_Full Time"]
X = X.drop(columns=[b for b in base_drop if b in X.columns]); X.insert(0, "const", 1.0)
Xv, yv = X.values, c.y.values
def nll(b):
    z = Xv @ b; return np.sum(np.logaddexp(0, z) - yv * z)
def grad(b):
    p = 1 / (1 + np.exp(-(Xv @ b))); return Xv.T @ (p - yv)
res = minimize(nll, np.zeros(Xv.shape[1]), jac=grad, method="BFGS")
b = res.x
# average predicted probability if everyone hired via each source
srcs = ["Employee Referral", "Social Media", "Careers Website", "Recruitment Agency", "Job Board"]
out = {}
for s in srcs:
    Xs = X.copy()
    for s2 in srcs:
        col = f"recruitment_source_{s2}"
        if col in Xs: Xs[col] = 1.0 if s2 == s else 0.0
    out[s] = (1 / (1 + np.exp(-(Xs.values @ b)))).mean() * 100
print("adjusted predicted first-year resignation %", {k: round(v, 1) for k, v in out.items()}, "conv", res.success)
# 3 DC day vs night absence
A = ab.merge(loc[["location_id", "site_type"]], on="location_id")
dcA = A[A.site_type.eq("Distribution Centre")]; dcH = hc[hc.site_type.eq("Distribution Centre")]
print("DC shift abs", (dcA.groupby("shift").working_days_lost.sum() / dcH.groupby("shift").available_working_days.sum() * 100).round(2).to_dict())
# Q1 highest each year?
A["y"] = A.start_date.dt.year; A["q"] = A.start_date.dt.quarter
H = hc.assign(y=hc.month_end_date.dt.year, q=hc.month_end_date.dt.quarter)
qy = (A.groupby(["y", "q"]).working_days_lost.sum() / H.groupby(["y", "q"]).available_working_days.sum() * 100).unstack().round(2)
print(qy)
# 4 grade-standardised mean gap and median gap Apr 2026
s = hc[hc.headcount_flag & hc.month_end_date.eq("2026-04-30")].merge(job[["job_id", "grade_id"]], on="job_id")
m, f = s[s.gender.eq("Male")], s[s.gender.eq("Female")]
raw = (m.hourly_rate.mean() - f.hourly_rate.mean()) / m.hourly_rate.mean() * 100
wm = m.grade_id.value_counts(normalize=True)
fstd = (wm * f.groupby("grade_id").hourly_rate.mean()).sum()
print("raw mean gap", round(raw, 2), "grade-standardised mean gap", round((m.hourly_rate.mean() - fstd) / m.hourly_rate.mean() * 100, 2))
# 5 reset cost recheck
h = hc[hc.headcount_flag]
a = h[h.month_end_date.eq("2025-03-31") & h.site_type.eq("Store")]
print("store weekly base bill Mar25", round((a.hourly_rate * a.contracted_hours_per_week).sum()))
