exec(open("audit3.py").read().replace('print("\\n".join(out))','out=[]'))
for y in [2024,2025,2026]:
    out.append(f"   {y} quarters: "+str({q:round(A[(A.q==q)&(A.start_date.dt.year==y)].working_days_lost.sum()/max(1,H[(H.q==q)&(H.month_end_date.dt.year==y)].available_working_days.sum())*100,2) for q in [1,2,3,4]}))
# Pay
P=H[H.hf&H.month_end_date.eq("2026-04-30")].merge(J[["job_id","grade_id"]],on="job_id").merge(G[["grade_id","grade_code"]],on="grade_id")
P["g"]=P.employee_id.map(E2.gender); P["svc"]=P.employee_id.map(E2.hire_date)
m,f=P[P.g.eq("Male")],P[P.g.eq("Female")]
chk("n",2793,len(P)); chk("men",1306,len(m)); chk("women",1487,len(f))
chk("med M",14.19,m.hourly_rate.median(),0.001); chk("med F",13.30,f.hourly_rate.median(),0.001)
chk("median gap",6.3,(m.hourly_rate.median()-f.hourly_rate.median())/m.hourly_rate.median()*100,0.01)
chk("mean gap",4.3,(m.hourly_rate.mean()-f.hourly_rate.mean())/m.hourly_rate.mean()*100,0.02)
for gc,grp in P.groupby("grade_code"):
    a,b=grp[grp.g=="Male"].hourly_rate,grp[grp.g=="Female"].hourly_rate
    gap=(a.median()-b.median())/a.median()*100 if len(a) and len(b) else float('nan')
    out.append(f"   {gc}: n {len(grp)} women {len(b)/len(grp)*100:.0f}% median gap {gap:.1f}")
g4=P[P.grade_code=="G4"]; out.append(f"   G4 tenure months median M {g4[g4.g=='Male'].tenure_months.median()} F {g4[g4.g=='Female'].tenure_months.median()}")
for st in ["Distribution Centre","Store","Contact Centre","Head Office"]:
    x=P[P.site_type==st]; out.append(f"   {st} male share {(x.g=='Male').mean()*100:.0f}%")
for s in ["Day","Night"]:
    x=P[P["shift"]==s]; out.append(f"   {s} male {(x.g=='Male').mean()*100:.0f}% mean rate {x.hourly_rate.mean():.2f} n {len(x)}")
dcp=P[P.site_type=="Distribution Centre"]; out.append(f"   DC day vs night median rate {dcp[dcp['shift']=='Day'].hourly_rate.median()} {dcp[dcp['shift']=='Night'].hourly_rate.median()}")
# Economics
st=lambda dte:H[H.hf&H.month_end_date.eq(dte)&H.site_type.eq("Store")]
s3=st("2025-03-31"); s7=st("2025-07-31")
wk=(s3.hourly_rate*s3.contracted_hours_per_week).sum(); chk("weekly base Mar25",607144,wk,0.001)
chk("extra pay",527000,wk*52*0.0167,0.002)
chk("hours diff",0.98,s7.contracted_hours_per_week.mean()-s3.contracted_hours_per_week.mean(),0.02)
chk("n jul",1805,len(s7)); chk("rate jul",13.45,s7.hourly_rate.mean(),0.002)
hrs=(s7.contracted_hours_per_week.mean()-s3.contracted_hours_per_week.mean())*len(s7)*s7.hourly_rate.mean()*52; chk("extra hours cost",1240000,hrs,0.01)
# like-for-like rise: same colleagues Mar->Jul 2025
def stay(types):
    x=H[H.hf&H.month_end_date.eq("2025-03-31")&H.site_type.isin(types)][["employee_id","hourly_rate","job_id"]].merge(
      H[H.hf&H.month_end_date.eq("2025-07-31")&H.site_type.isin(types)][["employee_id","hourly_rate","job_id"]],on="employee_id")
    x=x[x.job_id_x==x.job_id_y]; return (x.hourly_rate_y/x.hourly_rate_x-1).mean()*100
chk("rise store same job",8.54,stay(["Store"]),0.002); chk("rise DC+CC same job",6.87,stay(["Distribution Centre","Contact Centre"]),0.002)
chk("premium pts",1.67,stay(["Store"])-stay(["Distribution Centre","Contact Centre"]),0.005)
S_=H[H.site_type.eq("Store")]; C_=H[H.site_type.isin(["Distribution Centre","Contact Centre"])]
pr_=lambda d:d[d.per.eq("Pre-Reset")]; po_=lambda d:d[d.per.eq("Post-Reset")]
avoided=-((T(po_(S_))-T(pr_(S_)))-(T(po_(C_))-T(pr_(C_))))/100*(po_(S_).hf.sum()/po_(S_).month_end_date.nunique())
chk("avoided",287,avoided,0.005)
be=wk*52*0.0167/avoided; chk("break-even",1835,be,0.001); chk("break-even hrs",6151,(wk*52*0.0167+hrs)/avoided,0.001)
chk("saving @3000",862130,avoided*3000,0.001); chk("net pay",334886,avoided*3000-wk*52*0.0167,0.001); chk("net hours",-905446,avoided*3000-wk*52*0.0167-hrs,0.001)
chk("break-even 50%",3669,wk*52*0.0167/(avoided*0.5),0.001)
# entry rates vs NLW
for dte,nlw in [("2025-04-30",12.21),("2026-04-30",12.71),("2025-07-31",12.21)]:
    x=st(dte); out.append(f"   store min rate {dte}: {x.hourly_rate.min()} G1 median {x.hourly_rate.median()} vs NLW {nlw} -> {(x.hourly_rate.min()/nlw-1)*100:.1f}%")
# rating turnover
out.append("   turnover by rating: "+str({k:round(T(g),1) for k,g in H.groupby(H.performance_rating.fillna('None'))}))
print("\n".join(out))
