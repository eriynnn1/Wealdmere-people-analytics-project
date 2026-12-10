exec(open("audit1.py").read().split("out=[]")[0])
out=[]
def chk(name, claim, val, tol=0.051):
    ok = abs(claim-val)<=tol*max(1,abs(claim))
    out.append(("OK " if ok else "XX ")+f"{name}: claim {claim} | data {round(float(val),3)}")
S=H[H.site_type.eq("Store")]; pre=lambda d:d[d.per.eq("Pre-Reset")]; post=lambda d:d[d.per.eq("Post-Reset")]
rows=[]
for nm,g in S.groupby("site_name"):
    rows.append(dict(site=nm,fmt=g.store_format.iloc[0],pre=T(pre(g)),post=T(post(g)),hc=post(g).hf.sum()/15,
      oth_pre=((pre(g).vol)&~pre(g).lr.isin(["Pay","Hours and Scheduling"])).sum()/pre(g).hf.sum()*1200,
      oth_post=((post(g).vol)&~post(g).lr.isin(["Pay","Hours and Scheduling"])).sum()/post(g).hf.sum()*1200,
      ph_pre=((pre(g).vol)&pre(g).lr.isin(["Pay","Hours and Scheduling"])).sum()/pre(g).hf.sum()*1200))
d=pd.DataFrame(rows); d["chg"]=d.post-d.pre
chk("stores fell at all",50,(d.chg<0).sum()); chk("improved>2",49,(d.chg<-2).sum()); chk("limited",11,(d.chg>=-2).sum())
chk("thr5 improved",47,(d.chg<-5).sum())
chk("median chg",-14.0,d.chg.median(),0.004); chk("q1",-23.4,d.chg.quantile(.25),0.004); chk("q3",-5.9,d.chg.quantile(.75),0.01)
for f,v in [("Compact",-22.2),("Standard",-16.9),("Large Format",-15.9)]: chk("fmt avg "+f,v,d[d.fmt.eq(f)].chg.mean(),0.004)
out.append("   formats: "+str(d.fmt.value_counts().to_dict())+" limited by fmt "+str(d[d.chg>=-2].fmt.value_counts().to_dict()))
lim=d[d.chg>=-2]; chk("lim oth pre",14.6,lim.oth_pre.mean(),0.005); chk("lim oth post",24.0,lim.oth_post.mean(),0.005)
chk("9 top-right",9,((d.post>24.4)&(d.chg>=-2)).sum())
chk("r ph",-0.74,np.corrcoef(d.ph_pre,d.chg)[0,1],0.02); chk("r oth",-0.68,np.corrcoef(d.oth_pre,d.chg)[0,1],0.02)
chk("Doncaster chg",18.9,d.set_index("site").chg["Doncaster"],0.005); chk("Kingston",16.8,d.set_index("site").chg["Kingston upon Thames"],0.005)
# area teams from current hierarchy
mgr=E.set_index("employee_id").manager_employee_id.to_dict()
def path(e):
    p=[e]
    while pd.notna(mgr.get(p[-1])) and len(p)<12: p.append(int(mgr[p[-1]]))
    return p[::-1]
E["l3"]=E.employee_id.map(lambda e:(path(e)+[None]*3)[2])
EL=E.merge(L[["location_id","site_name","site_type"]],on="location_id")
team=EL[EL.site_type.eq("Store")].groupby("site_name").l3.agg(lambda x:x.value_counts().index[0])
d["team"]=d.site.map(team); S2=S.assign(team=S.site_name.map(team))
for t,g in S2.groupby("team"): out.append(f"   team {int(t)}: pre {T(pre(g)):.1f} post {T(post(g)):.1f} chg {T(post(g))-T(pre(g)):.1f} n_lim {(d[(d.team==t)].chg>=-2).sum()} top10 {d.nlargest(10,'post').team.eq(t).sum()}")
# store manager changes
Hs=S.copy(); 
sm=H.merge(J[["job_id","job_title"]],on="job_id")
out.append("   job titles w/ 'Store Manager': "+str(J[J.job_title.str.contains("Store Manager")].job_title.tolist()))
smr=sm[sm.job_title.eq("Store Manager")&sm.site_type.eq("Store")]
nmg=smr.groupby("site_name").employee_id.nunique(); d["nmgr"]=d.site.map(nmg)
chk("mgrs limited",1.8,d[d.chg>=-2].nmgr.mean(),0.03); chk("mgrs other",1.4,d[d.chg<-2].nmgr.mean(),0.03)
print("\n".join(out))
out=[]
chk("Large",-15.9,d[d.fmt.eq("Large Format")].chg.mean(),0.004)
t10=S2[S2.team==10]; out.append(f"   midlands exact chg {T(post(t10))-T(pre(t10)):.3f}")
out.append(f"   mgrs limited exact {d[d.chg>=-2].nmgr.mean():.3f} other {d[d.chg<-2].nmgr.mean():.3f}")
print("\n".join(out))
