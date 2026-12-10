import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from load import *
pd.set_option("display.width", 200)

# site-month panel: stores (treated) + DC + CC (controls), exclude HO and Transition
p = hc[hc.site_type.isin(["Store", "Distribution Centre", "Contact Centre"])].groupby(["location_id", "site_type", "month_end_date", "reset_period"]).agg(L=("is_vol_leave", "sum"), H=("headcount_flag", "sum")).reset_index()
p = p[p.H > 0]
p["y"] = p.L / p.H * 12 * 100  # annualised % for that site-month
p["treat"] = p.site_type.eq("Store").astype(float)
p["post"] = p.reset_period.eq("Post-Reset").astype(float)


def ols_cluster(y, X, w, cl):
    W = np.sqrt(w)[:, None]
    Xw, yw = X * W, y * W[:, 0]
    XtX_inv = np.linalg.pinv(Xw.T @ Xw)
    b = XtX_inv @ Xw.T @ yw
    u = (yw - Xw @ b)
    meat = np.zeros((X.shape[1], X.shape[1]))
    for c in np.unique(cl):
        idx = cl == c
        s = Xw[idx].T @ u[idx]
        meat += np.outer(s, s)
    G = len(np.unique(cl)); n, k = X.shape
    V = XtX_inv @ meat @ XtX_inv * G / (G - 1) * (n - 1) / (n - k)
    return b, np.sqrt(np.diag(V))


q = p[p.reset_period.isin(["Pre-Reset", "Post-Reset"])].copy()
# two-way FE: site dummies + month dummies + treat*post, weight by headcount
S = pd.get_dummies(q.location_id, prefix="s", drop_first=False).astype(float)
M = pd.get_dummies(q.month_end_date, prefix="m", drop_first=True).astype(float)
X = np.column_stack([(q.treat * q.post).values, S.values, M.values])
b, se = ols_cluster(q.y.values, X, q.H.values.astype(float), q.location_id.values)
print(f"TWFE DiD (headcount-weighted, site+month FE, SE clustered by site, {q.location_id.nunique()} sites): {b[0]:.1f} pts  SE {se[0]:.1f}  95% CI [{b[0]-1.96*se[0]:.1f}, {b[0]+1.96*se[0]:.1f}]")
# caveat: only 4 control sites -> cluster SE unreliable; also do a permutation / placebo
# placebo: fake reset April 2024 using pre-period only
pre = p[p.reset_period.eq("Pre-Reset")].copy()
pre["fpost"] = (pre.month_end_date >= "2024-10-31").astype(float)
S2 = pd.get_dummies(pre.location_id).astype(float); M2 = pd.get_dummies(pre.month_end_date, drop_first=True).astype(float)
X2 = np.column_stack([(pre.treat * pre.fpost).values, S2.values, M2.values])
b2, se2 = ols_cluster(pre.y.values, X2, pre.H.values.astype(float), pre.location_id.values)
print(f"Placebo (fake reset Oct 2024, pre-period only): {b2[0]:.1f} pts SE {se2[0]:.1f}")

# event study by quarter relative to April 2025 (store vs control), pooled rates
hc2 = hc[hc.site_type.isin(["Store", "Distribution Centre", "Contact Centre"])].copy()
hc2["grp"] = np.where(hc2.site_type.eq("Store"), "Store", "Control")
hc2["q"] = hc2.month_end_date.dt.to_period("Q").astype(str)
e = hc2.groupby(["q", "grp"]).agg(L=("is_vol_leave", "sum"), H=("headcount_flag", "sum")).reset_index()
e["t"] = e.L / e.H * 12 * 100
ev = e.pivot(index="q", columns="grp", values="t")
ev["gap"] = ev.Store - ev.Control
base = ev.loc[[q for q in ev.index if q < "2025Q2"], "gap"].mean()
ev["gap_vs_pre"] = ev.gap - base
print(ev.round(1))
ev.to_csv("out/event_quarter.csv")

# pre-trend slope check: monthly gap regressed on time in pre period
pm = hc2[hc2.reset_period.eq("Pre-Reset")].groupby(["month_end_date", "grp"]).agg(L=("is_vol_leave", "sum"), H=("headcount_flag", "sum")).reset_index()
pm["t"] = pm.L / pm.H * 12 * 100
g = pm.pivot(index="month_end_date", columns="grp", values="t"); g["gap"] = g.Store - g.Control
tt = np.arange(len(g)); sl = np.polyfit(tt, g.gap.values, 1)[0]
print(f"pre-period gap slope: {sl*12:.2f} pts per year (15 months)")
for c in ["Store", "Control"]:
    print(c, "pre slope per yr", round(np.polyfit(tt, g[c].values, 1)[0] * 12, 2))
