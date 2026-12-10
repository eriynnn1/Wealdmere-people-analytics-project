exec(open("audit1.py").read().split("out=[]")[0])
def stay(types,a="2025-03-31",b="2025-07-31"):
    x=H[H.hf&H.month_end_date.eq(a)&H.site_type.isin(types)][["employee_id","hourly_rate","job_id"]].merge(
      H[H.hf&H.month_end_date.eq(b)&H.site_type.isin(types)][["employee_id","hourly_rate","job_id"]],on="employee_id")
    x=x[x.job_id_x==x.job_id_y]; x["r"]=x.hourly_rate_y/x.hourly_rate_x-1; return x
for nm,t in [("store",["Store"]),("DC+CC",["Distribution Centre","Contact Centre"]),("DC",["Distribution Centre"]),("CC",["Contact Centre"]),("HO",["Head Office"])]:
    x=stay(t); print(nm,len(x),"median rise %.2f mean rise %.2f ratio-of-means %.2f"%(x.r.median()*100,x.r.mean()*100,(x.hourly_rate_y.mean()/x.hourly_rate_x.mean()-1)*100))
# placebo year: Mar 2024 -> Jul 2024 (no reset)
for nm,t in [("store",["Store"]),("DC+CC",["Distribution Centre","Contact Centre"])]:
    x=stay(t,"2024-03-31","2024-07-31"); print("2024",nm,"median %.2f mean %.2f"%(x.r.median()*100,x.r.mean()*100))
    x=stay(t,"2026-03-31","2026-07-31"); print("2026",nm,"median %.2f mean %.2f"%(x.r.median()*100,x.r.mean()*100))
