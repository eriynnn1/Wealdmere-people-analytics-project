# Independent audit, written from scratch (does not import load.py)
import pandas as pd, numpy as np, os
import os; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","data")+"/"
r=lambda n,**k: pd.read_csv(D+n+".csv",encoding="utf-8-sig",**k)
dd=r("dim_date",parse_dates=["date","month_end_date"],dtype={"year_month":str})
L=r("dim_location"); E=r("dim_employee",parse_dates=["hire_date","termination_date"])
H=r("fact_headcount_monthly",parse_dates=["month_end_date"]); J=r("dim_job"); G=r("dim_grade")
H["hf"]=H.headcount_flag.astype(str).str.upper().eq("TRUE")
per=dd.drop_duplicates("date").set_index("date").reset_period
H["per"]=H.month_end_date.map(per)
H=H.merge(L[["location_id","site_type","site_name","store_format"]],on="location_id")
E2=E.set_index("employee_id")
H["term"]=H.employee_id.map(E2.termination_date); H["ltype"]=H.employee_id.map(E2.leaver_type); H["lr"]=H.employee_id.map(E2.leaver_reason)
H["leave"]=H.term.notna() & (H.month_end_date==H.term+pd.offsets.MonthEnd(0))
H["vol"]=H.leave & H.ltype.eq("Voluntary")
def T(d,col="vol"): return d[col].sum()/d.hf.sum()*12*100
out=[]
def chk(name, claim, val, tol=0.051):
    ok = abs(claim-val)<=tol*max(1,abs(claim)) if isinstance(claim,(int,float)) else claim==val
    out.append(("OK " if ok else "XX ")+f"{name}: claim {claim} | data {round(val,3) if isinstance(val,float) else val}")
S=H[H.site_type.eq("Store")]; C=H[H.site_type.isin(["Distribution Centre","Contact Centre"])]
pre=lambda d:d[d.per.eq("Pre-Reset")]; post=lambda d:d[d.per.eq("Post-Reset")]
sp,so,cp,co=T(pre(S)),T(post(S)),T(pre(C)),T(post(C))
chk("store pre",41.8,sp,0.002); chk("store post",24.4,so,0.002); chk("comp pre",27.3,cp,0.002); chk("comp post",25.9,co,0.002)
chk("store change",-17.4,so-sp,0.003); chk("comp change",-1.5,co-cp,0.04); chk("DiD",-15.9,(so-sp)-(co-cp),0.004)
for st,a,b in [("Distribution Centre",23.3,22.9),("Contact Centre",37.8,33.6)]:
    d=H[H.site_type.eq(st)]; chk(st+" pre",a,T(pre(d)),0.002); chk(st+" post",b,T(post(d)),0.002)
ho=H[H.site_type.eq("Head Office")]; out.append(f"   head office post {T(post(ho)):.1f}")
# leavers per year
chk("store vol pre per yr",738,pre(S).vol.sum()/15*12,0.002); chk("store vol post per yr",441,post(S).vol.sum()/15*12,0.002)
hcpost=post(S).hf.sum()/15; chk("287 estimate",287,-((so-sp)-(co-cp))/100*hcpost,0.01)
# reasons per 100
def rr(d,cond): return (d.vol & cond(d)).sum()/d.hf.sum()*12*100
ph=lambda d:d.lr.isin(["Pay","Hours and Scheduling"])
chk("payhrs pre",22.2,rr(pre(S),ph),0.003); chk("payhrs post",6.6,rr(post(S),ph),0.01)
chk("other pre",19.6,rr(pre(S),lambda d:~ph(d)),0.003); chk("other post",17.8,rr(post(S),lambda d:~ph(d)),0.003)
for nm,c,v in [("Pay",lambda d:d.lr.eq("Pay"),-8.4),("Hours",lambda d:d.lr.eq("Hours and Scheduling"),-7.3),("Personal",lambda d:d.lr.eq("Personal Circumstances"),-1.4),("Career",lambda d:d.lr.eq("Career Progression"),1.6),("Else",lambda d:~d.lr.isin(["Pay","Hours and Scheduling","Personal Circumstances","Career Progression"]),-1.9)]:
    chk("wf "+nm,v,rr(post(S),c)-rr(pre(S),c),0.03)
chk("career pre",5.8,rr(pre(S),lambda d:d.lr.eq("Career Progression")),0.01); chk("career post",7.4,rr(post(S),lambda d:d.lr.eq("Career Progression")),0.01)
# top reason post among stores
pr=post(S)[post(S).vol].lr.value_counts(); out.append("   store post reasons top: "+str(pr.head(4).to_dict()))
pr0=pre(S)[pre(S).vol].lr.value_counts(); out.append("   store pre reasons top: "+str(pr0.head(4).to_dict()))
# Q3 same season
for y,a,b in [(2024,41.0,22.7),(2025,27.1,28.6),(2026,21.0,23.2)]:
    q=lambda d:d[(d.month_end_date.dt.year==y)&(d.month_end_date.dt.month.isin([7,8,9]))]
    chk(f"Q3 {y} store",a,T(q(S)),0.003); chk(f"Q3 {y} comp",b,T(q(C)),0.003)
chk("rate ratio",0.62,(so/sp)/(co/cp),0.01)
# CC eNPS & pay share
Ef=r("fact_engagement_survey"); Ef=Ef.merge(L[["location_id","site_type","site_name"]],on="location_id")
enps=lambda d:((d.enps_score>=9).mean()-(d.enps_score<=6).mean())*100
for w in ["October 2024","October 2025","June 2026"]:
    x=Ef[Ef.survey_wave.eq(w)]
    out.append(f"   eNPS {w}: store {enps(x[x.site_type.eq('Store')]):.0f} comp {enps(x[x.site_type.isin(['Distribution Centre','Contact Centre'])]):.0f} HO {enps(x[x.site_type.eq('Head Office')]):.0f} CC {enps(x[x.site_type.eq('Contact Centre')]):.0f}")
    xs=x[x.site_type.eq("Store")]; out.append(f"     store q rota {xs.q_rota_hours.mean():.2f} pay {xs.q_fair_pay.mean():.2f} career {xs.q_career.mean():.2f}")
cc=post(H[H.site_type.eq("Contact Centre")]); v=cc[cc.vol]; chk("CC pay share of exits post %",23,(v.lr.eq("Pay")).mean()*100,0.05)
out.append(f"   CC pay share all window {(H[(H.site_type=='Contact Centre')&H.vol].lr.eq('Pay')).mean()*100:.1f}")
# first-year
V=E[E.leaver_type.eq("Voluntary")&E.termination_date.notna()].copy(); V["sd"]=(V.termination_date-V.hire_date).dt.days
chk("vol leavers n",2224,len(V)); chk("first-yr share",52.4,(V.sd<365).mean()*100,0.002); chk("first-yr n",1165,(V.sd<365).sum()); chk("<3m share",23.4,(V.sd<91).mean()*100,0.003)
co_=E[(E.hire_date>="2024-01-01")&(E.hire_date<="2025-09-30")].copy(); chk("cohort",1920,len(co_))
co_["fy"]=co_.leaver_type.eq("Voluntary")&((co_.termination_date-co_.hire_date).dt.days<365)
co_["ret"]=~(co_.termination_date.notna()&((co_.termination_date-co_.hire_date).dt.days<365))
g=co_.groupby("recruitment_source").agg(n=("fy","size"),fy=("fy","mean"),ret=("ret","mean"))
out.append("   cohort by source:\n"+(g.assign(fy=g.fy*100,ret=g.ret*100,share=g.n/len(co_)*100).round(1)).to_string())
chk("JB fy",53.7,g.loc["Job Board","fy"]*100,0.002); chk("Ref fy",20.7,g.loc["Employee Referral","fy"]*100,0.003)
chk("JB n",697,g.loc["Job Board","n"]); chk("Ref n",271,g.loc["Employee Referral","n"])
chk("ret ref",72.7,g.loc["Employee Referral","ret"]*100,0.002); chk("ret jb",41.5,g.loc["Job Board","ret"]*100,0.003)
# age band
for a,v0 in [("18-24",54.4),("25-34",29.0)]:
    d=H[H.age_band.eq(a)]; chk("age "+a,v0,T(d),0.003)
d=H[H.age_band.eq("18-24")]; chk("18-24 pre",67.3,T(pre(d)),0.002); chk("18-24 post",41.6,T(post(d)),0.003)
out.append("   age bands: "+str({a:round(T(H[H.age_band.eq(a)]),1) for a in sorted(H.age_band.unique())}))
# store first-year share before/after
sv=H[H.vol & H.site_type.eq("Store")].copy(); sv["sd"]=(sv.term-sv.employee_id.map(E2.hire_date)).dt.days
chk("store fy share pre",54.8,(pre(sv).sd<365).mean()*100,0.003); chk("store fy share post",53.0,(post(sv).sd<365).mean()*100,0.003)
print("\n".join(out))
