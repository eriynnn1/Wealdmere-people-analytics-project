import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from load import *
s = hc[hc.headcount_flag & hc.month_end_date.eq("2026-04-30")].merge(job[["job_id", "grade_id"]], on="job_id").merge(grade[["grade_id", "grade_code"]], on="grade_id")
gcol = "grade_code"
m, f = s[s.gender.eq("Male")], s[s.gender.eq("Female")]
mw = m[gcol].value_counts(normalize=True); fw = f[gcol].value_counts(normalize=True)
w = f[gcol].map(mw/fw).fillna(0)
o = np.argsort(f.hourly_rate.values); cw = np.cumsum(w.values[o]); cw/=cw[-1]
wmed = f.hourly_rate.values[o][np.searchsorted(cw, .5)]
print("median M", m.hourly_rate.median(), "F", f.hourly_rate.median(), "F reweighted median", wmed, "adj median gap %", round((m.hourly_rate.median()-wmed)/m.hourly_rate.median()*100,2))
e = pd.read_csv("out/store_enps_t6.csv"); print(e.columns.tolist()); 
e = e[e.responses>=10] if "responses" in e else e
tcol=[c for c in e.columns if "turn" in c.lower() or "t6" in c.lower()]; ecol=[c for c in e.columns if "enps" in c.lower()]
print(tcol, ecol, len(e))
e["q"]=pd.qcut(e[ecol[0]],4,labels=[1,2,3,4])
print(e.groupby("q")[tcol[0]].mean())
for g in ["G1","G2","G3"]:
    a=m[m[gcol]==g].hourly_rate; b=f[f[gcol]==g].hourly_rate
    print(g, "M q25/50/75", a.quantile([.25,.5,.75]).round(2).tolist(), "F", b.quantile([.25,.5,.75]).round(2).tolist())
x=np.sort(f.hourly_rate.values[o]); 
for q in (.4,.45,.5,.55,.6):
    print(q, "M", m.hourly_rate.quantile(q).round(2), "Frw", f.hourly_rate.values[o][np.searchsorted(cw,q)].round(2))
