exec(open("audit1.py").read().split("out=[]")[0])
S=H[H.site_type.eq("Store")]; C=H[H.site_type.isin(["Distribution Centre","Contact Centre"])]
pre=lambda d:d[d.per.eq("Pre-Reset")]; post=lambda d:d[d.per.eq("Post-Reset")]
did=(T(post(S))-T(pre(S)))-(T(post(C))-T(pre(C)))
hc=post(S).hf.sum()/post(S).month_end_date.nunique(); avoided=-did/100*hc
st=lambda dte:H[H.hf&H.month_end_date.eq(dte)&H.site_type.eq("Store")]
s3,s7=st("2025-03-31"),st("2025-07-31")
pay=(s3.hourly_rate*s3.contracted_hours_per_week).sum()*52*0.0167
hrs=(s7.contracted_hours_per_week.mean()-s3.contracted_hours_per_week.mean())*len(s7)*s7.hourly_rate.mean()*52
print(f"avoided {avoided:.2f}  extra pay {pay:,.0f}  extra hours {hrs:,.0f}")
for sh in (1,0.75,0.5):
    cr=avoided*sh; print(f"share {sh:.0%}: credited {cr:.1f}  break-even {pay/cr:,.0f}  with hours {(pay+hrs)/cr:,.0f}  saving@3000 {cr*3000:,.0f}  net pay {cr*3000-pay:,.0f}  net with hours {cr*3000-pay-hrs:,.0f}")
