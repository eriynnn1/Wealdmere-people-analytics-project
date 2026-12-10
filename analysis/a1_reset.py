import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from load import *

out = {}
print("== Annualised voluntary turnover by group x period")
for g in ["Store", "Distribution Centre", "Contact Centre", "Head Office"]:
    row = []
    for p in ["Pre-Reset", "Transition", "Post-Reset"]:
        t, L, H = turnover(hc[(hc.group == g) & (hc.reset_period == p)])
        row.append(f"{p}: {t*100:.1f}% (L={L}, HCrows={H})")
    print(g, " | ".join(row))

ctrl = hc.site_type.isin(["Distribution Centre", "Contact Centre"])
st = hc.site_type.eq("Store")
res = {}
for name, m in [("Store", st), ("Control DC+CC", ctrl), ("DC", hc.site_type.eq("Distribution Centre")), ("CC", hc.site_type.eq("Contact Centre")), ("HO", hc.site_type.eq("Head Office")), ("Company", hc.site_type.notna())]:
    pre = turnover(hc[m & hc.reset_period.eq("Pre-Reset")])[0]
    post = turnover(hc[m & hc.reset_period.eq("Post-Reset")])[0]
    res[name] = (pre, post)
    print(f"{name:15s} pre {pre*100:5.1f}  post {post*100:5.1f}  change {100*(post-pre):+5.1f} pts ({(post/pre-1)*100:+.0f}%)")
did = (res["Store"][1] - res["Store"][0]) - (res["Control DC+CC"][1] - res["Control DC+CC"][0])
print(f"Simple DiD (store vs DC+CC): {did*100:+.1f} pts")

# monthly series
ms = hc.assign(grp=np.where(st, "Store", np.where(ctrl, "DC+CC", "HO"))).groupby(["year_month", "grp"]).agg(L=("is_vol_leave", "sum"), H=("headcount_flag", "sum")).reset_index()
ms["t"] = ms.L / ms.H * 12 * 100
pv = ms.pivot(index="year_month", columns="grp", values="t")

pv.to_csv("out/monthly_turnover.csv")

# rolling 3-month to smooth
ms3 = ms.sort_values(["grp","year_month"]).copy()
ms3["L3"] = ms3.groupby("grp").L.transform(lambda x: x.rolling(3).sum())
ms3["H3"] = ms3.groupby("grp").H.transform(lambda x: x.rolling(3).sum())
ms3["t3"] = ms3.L3 / ms3.H3 * 12 * 100
print(ms3.pivot(index="year_month", columns="grp", values="t3").round(1).iloc[2::3].to_string())

# Store-by-store change
s = hc[st & hc.reset_period.isin(["Pre-Reset", "Post-Reset"])].groupby(["site_name", "store_format", "region", "reset_period"]).agg(L=("is_vol_leave", "sum"), H=("headcount_flag", "sum")).reset_index()
s["t"] = s.L / s.H * 12 * 100
sp = s.pivot_table(index=["site_name", "store_format", "region"], columns="reset_period", values="t").reset_index()
sp["chg"] = sp["Post-Reset"] - sp["Pre-Reset"]
sz = s.pivot_table(index="site_name", columns="reset_period", values="H").rename(columns=lambda c: "H_" + c)
sp = sp.merge(sz, on="site_name")
sp["avg_hc_post"] = sp["H_Post-Reset"] / 15
sp = sp.sort_values("chg")
print(sp.round(1).to_string())
print("stores falling:", (sp.chg < 0).sum(), "of", len(sp), " median chg", sp.chg.median().round(1), " IQR", sp.chg.quantile([.25, .75]).round(1).tolist())
print(sp.groupby("store_format")[["Pre-Reset", "Post-Reset", "chg"]].mean().round(1))
print(sp.groupby("region")[["chg"]].mean().round(1).sort_values("chg"))
sp.to_csv("out/store_change.csv", index=False)
