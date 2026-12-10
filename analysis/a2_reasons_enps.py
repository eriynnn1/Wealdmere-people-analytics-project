import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from load import *

st = hc.site_type.eq("Store")
lv = hc[hc.is_vol_leave]
print("== Store voluntary leaver reasons, share within period")
r = lv[lv.site_type.eq("Store") & lv.reset_period.isin(["Pre-Reset", "Post-Reset"])]
t = pd.crosstab(r.leaver_reason, r.reset_period)
sh = (t / t.sum() * 100).round(1)
# also annualised rate per reason (leavers per 100 colleagues per year)
H = hc[st & hc.headcount_flag].groupby("reset_period").size()
rate = (t / H[t.columns] * 12 * 100).round(2)
print(pd.concat([t, sh.add_suffix(" %"), rate.add_suffix(" rate")], axis=1).sort_values("Pre-Reset", ascending=False))
rate.to_csv("out/store_reason_rates.csv")
print("== Control (DC+CC) reasons")
rc = lv[lv.site_type.isin(["Distribution Centre", "Contact Centre"]) & lv.reset_period.isin(["Pre-Reset", "Post-Reset"])]
tc = pd.crosstab(rc.leaver_reason, rc.reset_period)
Hc = hc[hc.site_type.isin(["Distribution Centre", "Contact Centre"]) & hc.headcount_flag].groupby("reset_period").size()
print((tc / Hc[tc.columns] * 12 * 100).round(2).sort_values("Pre-Reset", ascending=False))

print("== eNPS by group x wave")
eng["prom"] = eng.enps_score >= 9
eng["det"] = eng.enps_score <= 6
def enps(d):
    return (d.prom.mean() - d.det.mean()) * 100
g = eng.groupby(["survey_group", "survey_wave"]).apply(lambda d: pd.Series({"n": len(d), "enps": enps(d), "rota": d.q_rota_hours.mean(), "pay": d.q_fair_pay.mean(), "career": d.q_career.mean(), "mgr": d.q_manager.mean(), "wb": d.q_wellbeing.mean()}))
print(g.round(2).unstack(1).stack(0, future_stack=True) if False else g.round(2))

print("== store eNPS by site and wave; next-6-month turnover")
e = eng[eng.survey_group.eq("Store")].merge(loc[["location_id", "site_name"]], on="location_id")
se = e.groupby(["site_name", "survey_wave", "wave_close_date"]).apply(lambda d: pd.Series({"n": len(d), "enps": enps(d), "mgr": d.q_manager.mean(), "rota": d.q_rota_hours.mean(), "pay": d.q_fair_pay.mean()})).reset_index()
print("waves", se.groupby("survey_wave").agg(stores=("n", "size"), min_n=("n", "min"), med_n=("n", "median")))
print("store-waves with n<10:", (se.n < 10).sum())
rows = []
for _, r0 in se.iterrows():
    w0 = r0.wave_close_date + pd.offsets.MonthEnd(0)
    months = pd.date_range(w0 + pd.offsets.MonthEnd(1), periods=6, freq="ME")
    d = hc[(hc.site_name == r0.site_name) & hc.month_end_date.isin(months)]
    t6, L, Hh = turnover(d)
    rows.append({**r0.to_dict(), "t6": t6 * 100, "L6": L, "months": len(set(d.month_end_date)), "first": months[0].date(), "last": months[-1].date()})
x = pd.DataFrame(rows)
print(x.groupby("survey_wave")[["first", "last", "months"]].first())
x = x[x.n >= 10]
print("pooled r(enps, next6 turnover):", x[["enps", "t6"]].corr().iloc[0, 1].round(3), "n=", len(x))
for w, d in x.groupby("survey_wave"):
    print(" wave", w, "r=", d[["enps", "t6"]].corr().iloc[0, 1].round(3), "n=", len(d), " r(mgr,t6)=", d[["mgr", "t6"]].corr().iloc[0, 1].round(3))
# within store (demean by store) and between stores
x["enps_w"] = x.enps - x.groupby("site_name").enps.transform("mean")
x["t6_w"] = x.t6 - x.groupby("site_name").t6.transform("mean")
print("within-store r:", x[["enps_w", "t6_w"]].corr().iloc[0, 1].round(3))
b = x.groupby("site_name")[["enps", "t6"]].mean()
print("between-store r:", b.corr().iloc[0, 1].round(3))
# within wave (demean by wave) = cross-sectional
x["enps_c"] = x.enps - x.groupby("survey_wave").enps.transform("mean")
x["t6_c"] = x.t6 - x.groupby("survey_wave").t6.transform("mean")
print("within-wave (across stores) r:", x[["enps_c", "t6_c"]].corr().iloc[0, 1].round(3))
x.to_csv("out/store_enps_t6.csv", index=False)
