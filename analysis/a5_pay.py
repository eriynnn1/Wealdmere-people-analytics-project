import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True); os.chdir(os.path.dirname(os.path.abspath(__file__)))
from load import *
pd.set_option("display.width", 200)

def gap(d):
    m = d[d.gender.eq("Male")].hourly_rate.median(); f = d[d.gender.eq("Female")].hourly_rate.median()
    return (m - f) / m * 100, m, f, (d.gender.eq("Male")).sum(), (d.gender.eq("Female")).sum()

s = hc[hc.headcount_flag & hc.month_end_date.eq("2026-04-30")].merge(job[["job_id", "grade_id", "job_family"]], on="job_id").merge(grade[["grade_id", "grade_code"]], on="grade_id")
g, m, f, nm, nf = gap(s)
print(f"Apr 2026 median gap {g:.1f}%  male £{m:.2f} female £{f:.2f}  n M={nm} F={nf}")
mg = (s[s.gender.eq("Male")].hourly_rate.mean() - s[s.gender.eq("Female")].hourly_rate.mean()) / s[s.gender.eq("Male")].hourly_rate.mean() * 100
print(f"mean gap {mg:.1f}%")
# within grade
rows = []
for gc, d in s.groupby("grade_code"):
    gg, mm, ff, a, b = gap(d)
    rows.append(dict(grade=gc, gap=gg, male_med=mm, fem_med=ff, n_m=a, n_f=b, female_share=b / (a + b) * 100, mean_gap=(d[d.gender.eq('Male')].hourly_rate.mean()-d[d.gender.eq('Female')].hourly_rate.mean())/d[d.gender.eq('Male')].hourly_rate.mean()*100))
W = pd.DataFrame(rows); print(W.round(2))
W.to_csv("out/pay_within_grade.csv", index=False)
# headcount-weighted within-grade gap
print("weighted within-grade median gap:", round(np.average(W.gap, weights=W.n_m + W.n_f), 2))
# site type and shift mix
print(pd.crosstab(s.site_type, s.gender, normalize="index").round(3))
print(pd.crosstab(s.shift, s.gender, normalize="index").round(3), pd.crosstab(s.shift, s.gender))
print(s.groupby(["site_type"]).hourly_rate.median())
print(s.groupby(["shift"]).hourly_rate.median())
# job family
print(pd.crosstab(s.job_family, s.gender, normalize="index").round(2), s.groupby("job_family").hourly_rate.median())
# part-time
s["pt"] = s.contracted_hours_per_week < 37.5
print(pd.crosstab(s.pt, s.gender, normalize="columns").round(3))
# within site type & grade
for st_, d in s.groupby("site_type"):
    print(st_, "gap", round(gap(d)[0], 1), "n", len(d))
# Oaxaca-style: counterfactual if women had men's grade distribution but own within-grade medians
# simple reweighting with means by grade
mm = s[s.gender.eq("Male")]; ff = s[s.gender.eq("Female")]
wm = mm.grade_code.value_counts(normalize=True)
fmean_by_g = ff.groupby("grade_code").hourly_rate.mean()
mmean_by_g = mm.groupby("grade_code").hourly_rate.mean()
cf = (wm * fmean_by_g).sum()
print("mean M", mm.hourly_rate.mean().round(2), "mean F", ff.hourly_rate.mean().round(2), "F with male grade mix", round(cf, 2))
tot = mm.hourly_rate.mean() - ff.hourly_rate.mean()
print("share of mean gap explained by grade mix", round((cf - ff.hourly_rate.mean()) / tot * 100, 1))
# robustness: other snapshots
for d0 in ["2024-04-30", "2025-04-30", "2025-09-30", "2026-09-30"]:
    x = hc[hc.headcount_flag & hc.month_end_date.eq(d0)]
    print(d0, round(gap(x)[0], 1))
# rate vs band: gender within grade position
s2 = s.merge(grade, on=["grade_id", "grade_code"])
s2["pos"] = (s2.base_salary_fte - s2.band_min_2026_27) / (s2.band_max_2026_27 - s2.band_min_2026_27)
print(s2.groupby(["grade_code", "gender"]).pos.median().unstack().round(2))
# grade composition
print(pd.crosstab(s.grade_code, s.gender))
