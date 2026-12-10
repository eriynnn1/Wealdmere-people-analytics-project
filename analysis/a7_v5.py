import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from load import *
s = hc[hc.site_type.eq("Store")].copy()
s["payhrs"] = s.is_vol_leave & s.leaver_reason.isin(["Pay", "Hours and Scheduling"])
s["other"] = s.is_vol_leave & ~s.leaver_reason.isin(["Pay", "Hours and Scheduling"])
def rate(df, col): 
    H = df.headcount_flag.sum(); return df[col].sum()/H*12*100 if H else np.nan
rows=[]
for nm, g in s.groupby("site_name"):
    pre = g[g.reset_period.eq("Pre-Reset")]; post = g[g.reset_period.eq("Post-Reset")]
    preA = pre[pre.month_end_date <= "2024-07-31"]; preB = pre[pre.month_end_date > "2024-07-31"]
    rows.append(dict(site=nm, pre_tot=rate(pre,"is_vol_leave"), post_tot=rate(post,"is_vol_leave"),
        pre_ph=rate(pre,"payhrs"), pre_oth=rate(pre,"other"), post_oth=rate(post,"other"), post_ph=rate(post,"payhrs"),
        preA_ph=rate(preA,"payhrs"), preB_tot=rate(preB,"is_vol_leave"), hc=post.headcount_flag.sum()/15))
d = pd.DataFrame(rows); d["chg"]=d.post_tot-d.pre_tot
print("r(pre payhrs, chg)", d[["pre_ph","chg"]].corr().iloc[0,1].round(2))
print("r(pre other, chg)", d[["pre_oth","chg"]].corr().iloc[0,1].round(2))
print("r(pre total, chg)", d[["pre_tot","chg"]].corr().iloc[0,1].round(2))
# partial: regress chg on pre_ph and pre_tot
X = np.c_[np.ones(len(d)), d.pre_ph, d.pre_tot]; b = np.linalg.lstsq(X, d.chg, rcond=None)[0]
res = d.chg - X@b; sig2 = res@res/(len(d)-3); se = np.sqrt(np.diag(sig2*np.linalg.inv(X.T@X)))
print("chg ~ pre_ph + pre_tot", b.round(2), se.round(2))
# split sample: preA payhrs vs change from preB to post
d["chgB"] = d.post_tot - d.preB_tot
print("r(preA payhrs, chg preB->post)", d[["preA_ph","chgB"]].corr().iloc[0,1].round(2))
print("r(preA payhrs, post total)", d[["preA_ph","post_tot"]].corr().iloc[0,1].round(2))
print("r(pre payhrs, post other chg)", np.corrcoef(d.pre_ph, d.post_oth-d.pre_oth)[0,1].round(2))
# quadrants: x=chg, y=post_tot
for thr in (0,2,3,5): print("thr",thr,"improved",(d.chg< -thr).sum(),"limited",(d.chg>=-thr).sum())
hi = d.post_tot>24.4; lim = d.chg>=-2
print("quad: high&limited",(hi&lim).sum()," high&improved",(hi&~lim).sum()," low&improved",(~hi&~lim).sum()," low&limited",(~hi&lim).sum())
print(d.sort_values("post_tot",ascending=False).head(12)[["site","pre_tot","post_tot","chg"]].round(1))
# source static check
r = rec.dropna(subset=["hired_employee_id"]).merge(emp[["employee_id","recruitment_source"]], left_on="hired_employee_id", right_on="employee_id", how="left")
print("source match", (r.recruitment_source_x==r.recruitment_source_y).mean().round(3), len(r))
print(emp.recruitment_source.isna().sum(), emp.groupby("employee_id").recruitment_source.nunique().max())
# area team via manager chain level 3
mgr = emp.set_index("employee_id").manager_employee_id.to_dict()
def path(e):
    p=[e]
    while pd.notna(mgr.get(p[-1])) and len(p)<10: p.append(int(mgr[p[-1]]))
    return p[::-1]
emp["l3"] = emp.employee_id.map(lambda e: path(e)[2] if len(path(e))>2 else np.nan)
st = emp.merge(loc[["location_id","site_name","site_type"]], on="location_id")
st = st[st.site_type.eq("Store")].groupby("site_name").l3.agg(lambda x: x.mode().iloc[0])
d["team"] = d.site.map(st)
q = d[(d.post_tot>24.4)&(d.chg>=-2)]
print(q[["site","team","pre_tot","post_tot","chg"]].round(1))
for thr in (0,2,3,5):
    lim = d[d.chg>=-thr]; print(thr, "limited other pre->post", lim.pre_oth.mean().round(1), lim.post_oth.mean().round(1), "improved other", d[d.chg< -thr].pre_oth.mean().round(1), d[d.chg< -thr].post_oth.mean().round(1))
