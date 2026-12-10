exec(open("audit1.py").read().split("out=[]")[0])
out=[]
def chk(name, claim, val, tol=0.051):
    ok = abs(claim-val)<=tol*max(1,abs(claim))
    out.append(("OK " if ok else "XX ")+f"{name}: claim {claim} | data {round(float(val),3)}")
Ef=r("fact_engagement_survey",parse_dates=["wave_close_date"]).merge(L[["location_id","site_type","site_name"]],on="location_id")
enps=lambda x:((x>=9).mean()-(x<=6).mean())*100
sw=Ef[Ef.site_type.eq("Store")].groupby(["site_name","survey_wave"]).agg(n=("enps_score","size"),e=("enps_score",enps),close=("wave_close_date","first")).reset_index()
out.append(f"   store-waves <10: {(sw.n<10).sum()} of {len(sw)}")
rows=[]
for x in sw.itertuples():
    m=pd.date_range(x.close+pd.offsets.MonthEnd(1),periods=6,freq="ME")
    g=H[(H.site_name==x.site_name)&H.month_end_date.isin(m)]
    rows.append(dict(site=x.site_name,w=x.survey_wave,n=x.n,e=x.e,L=g.vol.sum(),Hh=g.hf.sum(),months=g.month_end_date.nunique()))
z=pd.DataFrame(rows); z["t"]=z.L/z.Hh*1200
tz=z[(z.n>=10)&z.w.isin(["October 2024","October 2025"])]
chk("n test",107,len(tz)); chk("r",-0.44,np.corrcoef(tz.e,tz.t)[0,1],0.03)
tz=tz.assign(q=pd.qcut(tz.e,4,labels=False)); g=tz.groupby("q")[["L","Hh"]].sum(); out.append("   quartiles pooled: "+str((g.L/g.Hh*1200).round(1).tolist()))
p=z[z.w.isin(["October 2024","October 2025"])&(z.n>=10)].pivot(index="site",columns="w",values=["e","t"]).dropna()
chk("change r",-0.08,np.corrcoef(p[("e","October 2025")]-p[("e","October 2024")],p[("t","October 2025")]-p[("t","October 2024")])[0,1],0.3); chk("n stores",50,len(p))
out.append(f"   June wave months available: {z[z.w=='June 2026'].months.max()}")
# Recruitment
R=r("fact_recruitment").merge(J[["job_id","job_family"]],on="job_id").merge(L[["location_id","site_type"]],on="location_id")
f=R[R.status.isin(["Filled","Offer Accepted"])]
chk("median ttf",21,f.days_to_fill.median()); out.append("   ttf by family: "+str(f.groupby("job_family").days_to_fill.median().sort_values().to_dict()))
out.append("   ttf by source: "+str(f[f.recruitment_source!="Internal"].groupby("recruitment_source").days_to_fill.median().to_dict()))
ex=R[R.recruitment_source!="Internal"]; acc=ex.groupby("recruitment_source").apply(lambda d:d.offers_accepted.sum()/d.offers.sum()*100,include_groups=False)
out.append("   acceptance: "+str(acc.round(1).to_dict()))
oth=ex[ex.recruitment_source!="Employee Referral"]; chk("other combined acc",79.6,oth.offers_accepted.sum()/oth.offers.sum()*100,0.002)
# requisitions per 100
R2=r("fact_recruitment",parse_dates=["opened_date"]).merge(L[["location_id","site_type"]],on="location_id")
R2["per"]=R2.opened_date.map(per)
def req(st,pp):
    n=((R2.site_type.isin(st))&(R2.per==pp)).sum(); h=H[H.site_type.isin(st)&H.per.eq(pp)].hf.sum(); return n/h*1200
s0,s1=req(["Store"],"Pre-Reset"),req(["Store"],"Post-Reset"); c0,c1=req(["Distribution Centre","Contact Centre"],"Pre-Reset"),req(["Distribution Centre","Contact Centre"],"Post-Reset")
chk("store req chg %",-39,(s1/s0-1)*100,0.03); chk("comp req chg %",-13,(c1/c0-1)*100,0.08)
# Absence
A=r("fact_absence",parse_dates=["start_date"]).merge(L[["location_id","site_type"]],on="location_id")
A["q"]=A.start_date.dt.quarter; A["per"]=A.start_date.map(per)
H["q"]=H.month_end_date.dt.quarter
chk("company abs",2.71,A.working_days_lost.sum()/H.available_working_days.sum()*100,0.003)
for st in ["Store","Distribution Centre","Contact Centre","Head Office"]:
    out.append(f"   abs {st}: {A[A.site_type==st].working_days_lost.sum()/H[H.site_type==st].available_working_days.sum()*100:.2f}")
dc=lambda d:d[d.site_type.eq("Distribution Centre")]
for s,v in [("Day",2.78),("Night",5.80)]: chk("DC "+s,v,dc(A)[dc(A)["shift"]==s].working_days_lost.sum()/dc(H)[dc(H)["shift"]==s].available_working_days.sum()*100,0.003)
for q,v in [(1,3.33),(3,2.28)]: chk(f"Q{q}",v,A[A.q==q].working_days_lost.sum()/H[H.q==q].available_working_days.sum()*100,0.003)
out.append("   by quarter: "+str({q:round(A[A.q==q].working_days_lost.sum()/H[H.q==q].available_working_days.sum()*100,2) for q in [1,2,3,4]}))
out.append("   Q1 by year: "+str({y:round(A[(A.q==1)&(A.start_date.dt.year==y)].working_days_lost.sum()/H[(H.q==1)&(H.month_end_date.dt.year==y)].available_working_days.sum()*100,2) for y in [2024,2025,2026]}))
lt=A.is_long_term.astype(str).str.upper().eq("TRUE"); chk("long-term share",41.4,A[lt].working_days_lost.sum()/A.working_days_lost.sum()*100,0.003)
rs=A.groupby("absence_reason").working_days_lost.sum()/A.working_days_lost.sum()*100; out.append("   reasons: "+str(rs.round(1).sort_values(ascending=False).to_dict()))
for st,a,b in [("Store",2.55,2.19),("Distribution Centre",4.19,3.82),("Contact Centre",4.09,3.67)]:
    f0=lambda pp:A[(A.site_type==st)&(A.per==pp)].working_days_lost.sum()/H[(H.site_type==st)&(H.per==pp)].available_working_days.sum()*100
    chk("abs "+st+" pre",a,f0("Pre-Reset"),0.004); chk("abs "+st+" post",b,f0("Post-Reset"),0.004)
print("\n".join(out))
