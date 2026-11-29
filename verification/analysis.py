# %% [markdown]
# # Health Track: reproducible analysis
# 10Alytics Global Hackathon 2026, Track 1 (Health), SDG 12 lens.
#
# **Synthetic data (training scenario).** Every figure in the supplied CSVs is simulated; nothing here is real-world evidence.
#
# This notebook reproduces (1) every headline number used in the dashboard and report, and (2) the exploratory tests behind the
# supply, wastage, procurement and environmental sections. Run it from the repository root; it reads `data/` and writes `outputs/`.
#
# Conventions used throughout (same as the Power BI report):
# * Averages are **simple averages across the fictional regions** (equal weights) unless stated.
# * **EU** = the 10 EU member countries in the dataset (`is_eu_member = TRUE`); EU values are the equal mean of those regions.
# * Pandemic phases come from the `date` table (`pandemic_phase`).

# %%
import os
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

DATA = Path(os.environ.get("DATA_DIR", "data"))
OUT = Path(os.environ.get("OUT_DIR", "outputs"))
OUT.mkdir(exist_ok=True)

country = pd.read_csv(DATA / "country.csv", encoding="utf-8-sig")
date = pd.read_csv(DATA / "date.csv", encoding="utf-8-sig")
fact = pd.read_csv(DATA / "fact_health_performance.csv", encoding="utf-8-sig")
work = pd.read_csv(DATA / "workforce.csv", encoding="utf-8-sig")

m = fact.merge(country, on="country_id").merge(date, on="date_id")        # 5,936 region-quarters
wm = work.merge(country, on="country_id")                                  # 1,484 region-years (survey = Q4)
print(len(m), "region-quarters;", len(wm), "region-years;", m.country_name.nunique(), "countries")

UK = "United Kingdom"
NORDIC_DE = ["Sweden", "Norway", "Denmark", "Finland", "Germany"]
rows = []  # headline numbers


def add(area, name, value, definition, cut, period):
    rows.append(dict(area=area, number=name, value=value, definition=definition, filters_cut=cut, period=period))


# %% [markdown]
# ## 1. Pandemic shock in acute care

# %%
ph = m.groupby("pandemic_phase").icu_occupancy_pct.mean()
pre, acute = ph["Pre-Pandemic"], ph["Acute Pandemic"]
add("1", "ICU occupancy, pre-pandemic (%)", round(pre, 1), "Mean of icu_occupancy_pct", "pandemic_phase = Pre-Pandemic", "2018 Q1-2020 Q1")
add("1", "ICU occupancy, acute phase (%)", round(acute, 1), "Mean of icu_occupancy_pct", "pandemic_phase = Acute Pandemic", "2020 Q2-2021 Q3")
add("1", "ICU occupancy change (pts)", round(acute - pre, 1), "ICU Acute minus ICU Pre", "all regions", "acute minus pre")
add("1", "ICU occupancy, recovery / post (%)", f"{ph['Recovery']:.1f} / {ph['Post-Pandemic']:.1f}", "Mean of icu_occupancy_pct", "Recovery; Post-Pandemic", "2021 Q4-2022 Q4; 2023 Q1-2024 Q4")

c_pre = m[m.pandemic_phase == "Pre-Pandemic"].groupby("country_name").icu_occupancy_pct.mean()
c_ac = m[m.pandemic_phase == "Acute Pandemic"].groupby("country_name").icu_occupancy_pct.mean()
icu_ch = (c_ac - c_pre).sort_values(ascending=False)
add("1", "Countries with higher ICU occupancy in acute phase", f"{(icu_ch > 0).sum()} of {len(icu_ch)}", "Country mean (acute) > country mean (pre)", "country level", "acute vs pre")
add("1", "ICU change, range across countries (pts)", f"{icu_ch.min():.1f} ({icu_ch.idxmin()}) to {icu_ch.max():.1f} ({icu_ch.idxmax()})", "Country mean acute minus country mean pre", "country level", "acute vs pre")
add("1", "ICU change, median across countries (pts)", round(icu_ch.median(), 1), "Median of the 32 country changes", "country level", "acute vs pre")

ed = m.groupby("year_quarter").ed_4hr_pct.mean()
ed_pre = m[m.pandemic_phase == "Pre-Pandemic"].ed_4hr_pct.mean()
add("1", "ED 4-hour, pre-pandemic (%)", round(ed_pre, 1), "Mean of ed_4hr_pct", "Pre-Pandemic", "2018 Q1-2020 Q1")
add("1", "ED 4-hour, lowest quarter (%)", f"{ed.min():.1f} ({ed.idxmin()})", "Quarterly mean of ed_4hr_pct across all regions", "all regions", "all quarters")
add("1", "ED 4-hour, 2024 Q4 (%)", round(ed.iloc[-1], 1), "Quarterly mean of ed_4hr_pct", "all regions", "2024 Q4")
add("1", "ED 4-hour, biggest single-quarter drop (pts)", f"{ed.diff().min():.1f} ({ed.diff().idxmin()})", "Quarter-on-quarter change in the quarterly mean", "all regions", "all quarters")
add("1", "Countries with ED 4-hour below the pre-pandemic baseline in 2024 Q4", "see check below", "country mean 2024 Q4 < country mean Pre-Pandemic", "country level", "2024 Q4")
ed_c_pre = m[m.pandemic_phase == "Pre-Pandemic"].groupby("country_name").ed_4hr_pct.mean()
ed_c_24 = m[m.year_quarter == "2024 Q4"].groupby("country_name").ed_4hr_pct.mean()
rows[-1]["value"] = f"{(ed_c_24 < ed_c_pre).sum()} of {len(ed_c_pre)}"

resp = m.groupby("year_quarter").respiratory_illness_pct.mean()
base = m[m.year.isin([2018, 2019])].respiratory_illness_pct.mean()
back = resp[(resp.index > resp.idxmax()) & (resp <= base + 0.05)].index[0]
add("1", "Respiratory illness baseline (%)", round(base, 2), "Mean of respiratory_illness_pct", "years 2018-2019", "2018-2019")
add("1", "Respiratory illness peak (%)", f"{resp.max():.1f} ({resp.idxmax()})", "Quarterly mean across all regions", "all regions", "all quarters")
add("1", "Respiratory illness first quarter back at baseline after the peak", back, "First quarter after the peak with quarterly mean <= baseline + 0.05", "all regions", "after peak")

# %% [markdown]
# ## 2. Elective backlog and who recovered

# %%
w19 = m[m.year == 2019].groupby("country_name").elective_wait_weeks.mean()
w21 = m[m.year == 2021].groupby("country_name").elective_wait_weeks.mean()
wch = (w21 - w19).sort_values(ascending=False)
add("2", "Elective wait 2019 -> 2021, overall (weeks)", f"{m[m.year==2019].elective_wait_weeks.mean():.1f} -> {m[m.year==2021].elective_wait_weeks.mean():.1f}", "Mean of elective_wait_weeks", "all regions", "2019; 2021")
add("2", "Countries with a higher wait in 2021 than 2019", f"{(wch > 0).sum()} of {len(wch)}", "Country mean 2021 minus country mean 2019 > 0", "country level", "2019 vs 2021")
add("2", "Wait change, range (weeks)", f"{wch.min():.1f} ({wch.idxmin()}) to {wch.max():.1f} ({wch.idxmax()})", "Country change 2019 -> 2021", "country level", "2019 vs 2021")
med = wch.median()
add("2", "Countries within 2 weeks of the median rise", f"{((wch - med).abs() <= 2).sum()} of {len(wch)} (median {med:.1f})", "|country change - median change| <= 2 weeks (our definition of 'similar')", "country level", "2019 vs 2021")

nd = m[m.country_name.isin(NORDIC_DE)]
nd_y = nd.groupby("year").elective_wait_weeks.mean()
add("2", "Nordic countries + Germany wait: 2019 / 2021 / 2024 (weeks)", f"{nd_y[2019]:.1f} / {nd_y[2021]:.1f} / {nd_y[2024]:.1f}", "Mean of elective_wait_weeks", "Sweden, Norway, Denmark, Finland, Germany", "by year; quarterly view from 2021 Q4")

uk = m[m.country_name == UK]
eu = m[m.is_eu_member == True]
uk_w, eu_w = uk.groupby("year").elective_wait_weeks.mean(), eu.groupby("year").elective_wait_weeks.mean()
add("2", "UK elective wait 2019 -> 2024 (weeks)", f"{uk_w[2019]:.1f} -> {uk_w[2024]:.1f}", "Mean of elective_wait_weeks", "United Kingdom regions", "2019; 2024")
add("2", "EU elective wait 2019 -> 2024 (weeks)", f"{eu_w[2019]:.1f} -> {eu_w[2024]:.1f}", "Equal mean of EU regions", "is_eu_member = TRUE", "2019; 2024")

# %% [markdown]
# ## 3. Health spending (nominal USD per person)

# %%
uk_s, eu_s = uk.groupby("year").health_spend_per_capita_usd.mean(), eu.groupby("year").health_spend_per_capita_usd.mean()
add("3", "UK spend per person, 2018-2024 mean (USD)", f"{uk.health_spend_per_capita_usd.mean():,.0f}", "Mean of health_spend_per_capita_usd", "United Kingdom", "2018-2024")
add("3", "EU spend per person, 2018-2024 mean (USD)", f"{eu.health_spend_per_capita_usd.mean():,.0f}", "Equal mean of EU regions (not population-weighted)", "is_eu_member = TRUE", "2018-2024")
add("3", "UK / EU spend per person, 2024 (USD)", f"{uk_s[2024]:,.0f} / {eu_s[2024]:,.0f}", "Mean by year", "UK; EU", "2024")
add("3", "UK minus EU spend, 2024 (USD)", f"{uk_s[2024]-eu_s[2024]:,.0f}", "UK mean minus EU mean", "UK; EU", "2024")
add("3", "Years in which UK spend is below the EU mean", f"{(uk_s < eu_s).sum()} of {len(uk_s)}", "UK mean < EU mean by year", "UK; EU", "2018-2024")

# %% [markdown]
# ## 4. Workforce under strain

# %%
bo = wm.groupby("survey_year").burnout_index.mean()
add("4", "Burnout index peak", f"{bo.max():.1f} ({bo.idxmax()})", "Mean of burnout_index by survey_year", "all regions", "2018-2024")
add("4", "Burnout index 2018 / 2024", f"{bo[2018]:.1f} / {bo[2024]:.1f}", "Mean by year", "all regions", "2018; 2024")
r, p = stats.pearsonr(wm.vacancy_rate_pct, wm.burnout_index)
add("4", "Vacancy vs burnout, Pearson r", f"{r:.2f} (n={len(wm)})", "Pearson r over region-year observations", "all regions, all years (descriptive only)", "2018-2024")
ukw, euw = wm[wm.country_name == UK], wm[wm.is_eu_member == True]
add("4", "UK vs EU vacancy rate, 2018-2024 mean (%)", f"{ukw.vacancy_rate_pct.mean():.1f} vs {euw.vacancy_rate_pct.mean():.1f}", "Mean of vacancy_rate_pct", "UK; EU", "2018-2024")
add("4", "UK vs EU vacancy rate, 2022 (%)", f"{ukw[ukw.survey_year==2022].vacancy_rate_pct.mean():.1f} vs {euw[euw.survey_year==2022].vacancy_rate_pct.mean():.1f}", "Mean of vacancy_rate_pct", "UK; EU", "2022")
hi = wm[(wm.income_group == "High income") & (wm.country_name != UK)]
bu, bh = ukw.groupby("survey_year").burnout_index.mean(), hi.groupby("survey_year").burnout_index.mean()
add("4", "Burnout 2022 -> 2024, UK", f"{bu[2022]:.1f} -> {bu[2024]:.1f} ({bu[2024]-bu[2022]:+.1f})", "Mean of burnout_index", "United Kingdom", "2022; 2024")
add("4", "Burnout 2022 -> 2024, other high-income", f"{bh[2022]:.1f} -> {bh[2024]:.1f} ({bh[2024]-bh[2022]:+.1f})", "Mean of burnout_index", "income_group = High income, excluding UK (18 countries)", "2022; 2024")

# %% [markdown]
# ## 5. Long-running disease trends (recorded values)

# %%
cv = m.groupby(["year", "who_region"]).cardiovascular_prevalence_pct.mean().unstack()
dm_ = m.groupby(["year", "who_region"]).diabetes_prevalence_pct.mean().unstack()
add("5", "Cardiovascular, highest region 2018 -> 2024 (%)", f"{cv.loc[2024].idxmax()}: {cv.loc[2018, cv.loc[2024].idxmax()]:.1f} -> {cv.loc[2024].max():.1f}", "Mean of cardiovascular_prevalence_pct (crude, all-age)", "by WHO region", "2018; 2024")
add("5", "Cardiovascular, regions rising 2018 -> 2024", f"{(cv.loc[2024] > cv.loc[2018]).sum()} of {cv.shape[1]}", "2024 mean > 2018 mean", "by WHO region", "2018; 2024")
add("5", "Diabetes, highest region 2018 -> 2024 (%)", f"{dm_.loc[2024].idxmax()}: {dm_.loc[2018, dm_.loc[2024].idxmax()]:.1f} -> {dm_.loc[2024].max():.1f}", "Mean of diabetes_prevalence_pct (age-adjusted, adults 20-79)", "by WHO region", "2018; 2024")
add("5", "Diabetes, regions rising 2018 -> 2024", f"{(dm_.loc[2024] > dm_.loc[2018]).sum()} of {dm_.shape[1]}", "2024 mean > 2018 mean", "by WHO region", "2018; 2024")
ca = m[m.income_group.isin(["High income", "Low income"])].groupby(["year", "income_group"]).cancer_incidence_per_100k.mean().unstack()
add("5", "Recorded cancer incidence per 100k, high income 2018 -> 2024", f"{ca.loc[2018,'High income']:.1f} -> {ca.loc[2024,'High income']:.1f}", "Mean of cancer_incidence_per_100k (crude, all-age)", "income_group = High income", "2018; 2024")
add("5", "Recorded cancer incidence per 100k, low income 2018 -> 2024", f"{ca.loc[2018,'Low income']:.1f} -> {ca.loc[2024,'Low income']:.1f}", "Mean of cancer_incidence_per_100k (crude, all-age)", "income_group = Low income", "2018; 2024")
add("5", "High-income / low-income recorded cancer ratio, 2024", round(ca.loc[2024, "High income"] / ca.loc[2024, "Low income"], 1), "Ratio of the two means", "High vs Low income", "2024")

exc = m.groupby("pandemic_phase").excess_mortality_per_100k.mean()
add("Extra", "Excess mortality per 100k per quarter, by phase", " / ".join(f"{exc[k]:.1f}" for k in ["Pre-Pandemic", "Acute Pandemic", "Recovery", "Post-Pandemic"]), "Mean of excess_mortality_per_100k", "Pre / Acute / Recovery / Post", "by phase")
add("Extra", "Length of stay range across years (days)", f"{m.groupby('year').avg_length_of_stay_days.mean().min():.2f} to {m.groupby('year').avg_length_of_stay_days.mean().max():.2f}", "Mean of avg_length_of_stay_days by year", "all regions", "2018-2024")
add("Extra", "30-day readmission range across years (%)", f"{m.groupby('year').readmission_30d_pct.mean().min():.2f} to {m.groupby('year').readmission_30d_pct.mean().max():.2f}", "Mean of readmission_30d_pct by year", "all regions", "2018-2024")

headline = pd.DataFrame(rows)
headline.to_csv(OUT / "headline_numbers.csv", index=False)
print(headline.to_string(index=False))

# %% [markdown]
# ## 6. Supply availability, wastage and procurement: what we tested
# The test list below was fixed before the results were read. Three cuts are used:
# * **Country level (n = 32):** country means over 2018-2024.
# * **High income only (n = 19):** same, restricted to high-income countries, to see whether a pattern is just the rich-poor gap.
# * **Within region and year (n = 1,484):** region-year observations after removing each region's own mean and each year's mean,
#   so the shared pandemic timeline cannot create a pattern.
#
# Many tests are run, so a few p-values near 0.05 are expected by chance; those are hypotheses, not findings.

# %%
q4 = fact.merge(work[["system_id", "date_id", "survey_year", "doctors_per_1000", "nurses_per_1000", "vacancy_rate_pct",
                      "burnout_index", "international_recruit_pct"]], on=["system_id", "date_id"]).merge(country, on="country_id")

kc = m.groupby("country_name").agg(spend=("health_spend_per_capita_usd", "mean"), beds=("beds_per_1000", "mean"), icu=("icu_occupancy_pct", "mean"),
                                   ed=("ed_4hr_pct", "mean"), wait=("elective_wait_weeks", "mean"), los=("avg_length_of_stay_days", "mean"),
                                   readm=("readmission_30d_pct", "mean"), mort=("mortality_per_1000", "mean"))
kc = kc.join(wm.groupby("country_name").agg(doc=("doctors_per_1000", "mean"), nur=("nurses_per_1000", "mean"), vac=("vacancy_rate_pct", "mean"),
                                            burn=("burnout_index", "mean"), rec=("international_recruit_pct", "mean")))
kc = kc.join(country.set_index("country_name")[["income_group"]])
khi = kc[kc.income_group == "High income"]

# panel with region and year effects removed
pcols = ["vacancy_rate_pct", "burnout_index", "ed_4hr_pct", "elective_wait_weeks", "icu_occupancy_pct", "mortality_per_1000", "readmission_30d_pct",
         "health_spend_per_capita_usd", "doctors_per_1000", "nurses_per_1000", "international_recruit_pct", "avg_length_of_stay_days", "beds_per_1000"]
adj = q4.copy()
for c in pcols:
    adj[c] = adj[c] - adj.groupby("system_id")[c].transform("mean")
    adj[c] = adj[c] - adj.groupby("survey_year")[c].transform("mean")

NAMES = dict(beds="Beds per 1,000", doc="Doctors per 1,000", nur="Nurses per 1,000", rec="International recruitment %", vac="Vacancy rate %", burn="Burnout index",
             los="Length of stay", readm="30-day readmissions", spend="Health spend per person", ed="ED 4-hour %", wait="Elective wait", icu="ICU occupancy %",
             mort="Mortality per 1,000")
PANEL = dict(vacancy_rate_pct="Vacancy rate %", burnout_index="Burnout index", ed_4hr_pct="ED 4-hour %", elective_wait_weeks="Elective wait",
             icu_occupancy_pct="ICU occupancy %", mortality_per_1000="Mortality per 1,000", readmission_30d_pct="30-day readmissions",
             health_spend_per_capita_usd="Health spend per person", doctors_per_1000="Doctors per 1,000", nurses_per_1000="Nurses per 1,000",
             international_recruit_pct="International recruitment %", avg_length_of_stay_days="Length of stay", beds_per_1000="Beds per 1,000")


def label(r_):
    a = abs(r_)
    return "very weak / none" if a < 0.2 else "weak" if a < 0.4 else "moderate" if a < 0.6 else "strong"


tests = []


def run(topic, x, y, df, xn, yn, cut):
    d = df[[x, y]].dropna()
    r_, p_ = stats.pearsonr(d[x], d[y])
    rho, _ = stats.spearmanr(d[x], d[y])
    tests.append(dict(topic=topic, x=xn, y=yn, cut=cut, n=len(d), pearson_r=round(r_, 2), spearman_rho=round(rho, 2), p_value=round(p_, 4), strength=label(r_)))


COUNTRY_TESTS = [("Supply", "beds", "ed"), ("Supply", "beds", "wait"), ("Supply", "beds", "icu"), ("Supply", "doc", "wait"), ("Supply", "nur", "ed"),
                 ("Supply", "doc", "vac"), ("Supply", "nur", "vac"), ("Supply", "rec", "vac"), ("Supply", "rec", "burn"), ("Supply", "doc", "burn"),
                 ("Wastage proxy", "los", "readm"), ("Wastage proxy", "los", "wait"), ("Wastage proxy", "los", "ed"), ("Wastage proxy", "readm", "ed"),
                 ("Wastage proxy", "readm", "wait"), ("Wastage proxy", "readm", "burn"), ("Wastage proxy", "los", "beds"),
                 ("Procurement proxy", "spend", "ed"), ("Procurement proxy", "spend", "wait"), ("Procurement proxy", "spend", "los"),
                 ("Procurement proxy", "spend", "readm"), ("Procurement proxy", "spend", "icu"), ("Procurement proxy", "spend", "mort"),
                 ("Procurement proxy", "spend", "vac"), ("Procurement proxy", "spend", "burn"), ("Procurement proxy", "spend", "doc"),
                 ("Procurement proxy", "spend", "beds")]
for topic, a, b in COUNTRY_TESTS:
    run(topic, a, b, kc, NAMES[a], NAMES[b], "Country level, all 32")
    run(topic, a, b, khi, NAMES[a], NAMES[b], "Country level, 19 high-income")

PANEL_TESTS = [("Staff pressure", "vacancy_rate_pct", "ed_4hr_pct"), ("Staff pressure", "vacancy_rate_pct", "elective_wait_weeks"),
               ("Staff pressure", "vacancy_rate_pct", "icu_occupancy_pct"), ("Staff pressure", "vacancy_rate_pct", "mortality_per_1000"),
               ("Staff pressure", "vacancy_rate_pct", "readmission_30d_pct"), ("Staff pressure", "burnout_index", "ed_4hr_pct"),
               ("Staff pressure", "burnout_index", "elective_wait_weeks"), ("Staff pressure", "burnout_index", "icu_occupancy_pct"),
               ("Staff pressure", "vacancy_rate_pct", "burnout_index"), ("Supply", "doctors_per_1000", "elective_wait_weeks"),
               ("Supply", "nurses_per_1000", "ed_4hr_pct"), ("Supply", "nurses_per_1000", "vacancy_rate_pct"),
               ("Supply", "international_recruit_pct", "vacancy_rate_pct"), ("Supply", "beds_per_1000", "ed_4hr_pct"),
               ("Wastage proxy", "avg_length_of_stay_days", "elective_wait_weeks"), ("Wastage proxy", "readmission_30d_pct", "ed_4hr_pct"),
               ("Procurement proxy", "health_spend_per_capita_usd", "ed_4hr_pct"), ("Procurement proxy", "health_spend_per_capita_usd", "elective_wait_weeks"),
               ("Procurement proxy", "health_spend_per_capita_usd", "vacancy_rate_pct")]
for topic, a, b in PANEL_TESTS:
    run(topic, a, b, q4, PANEL[a], PANEL[b], "Region-year, raw (n=1,484)")
    run(topic, a, b, adj, PANEL[a], PANEL[b], "Region-year, region and year effects removed")

# spend growth vs change in access (country level)
a18, a24 = m[m.year == 2018].groupby("country_name").mean(numeric_only=True), m[m.year == 2024].groupby("country_name").mean(numeric_only=True)
g = pd.DataFrame({"spend_growth_pct": (a24.health_spend_per_capita_usd / a18.health_spend_per_capita_usd - 1) * 100,
                  "ed_change_pts": a24.ed_4hr_pct - a18.ed_4hr_pct, "wait_change_weeks": a24.elective_wait_weeks - a18.elective_wait_weeks})
run("Procurement proxy", "spend_growth_pct", "ed_change_pts", g, "Spend growth 2018-24 %", "Change in ED 4-hour (pts)", "Country level, all 32")
run("Procurement proxy", "spend_growth_pct", "wait_change_weeks", g, "Spend growth 2018-24 %", "Change in elective wait (weeks)", "Country level, all 32")
add("Extra", "Spend growth 2018 -> 2024 across countries (%)", f"{g.spend_growth_pct.min():.1f} to {g.spend_growth_pct.max():.1f}", "2024 mean / 2018 mean - 1 per country (nominal USD)", "country level", "2018 vs 2024")
add("Extra", "Countries where ED 4-hour fell 2018 -> 2024", f"{(g.ed_change_pts < 0).sum()} of {len(g)} (range {g.ed_change_pts.min():.1f} to {g.ed_change_pts.max():.1f} pts)", "2024 mean minus 2018 mean per country", "country level", "2018 vs 2024")

# supply levels UK vs EU
sup = pd.DataFrame({
    "UK": [m[m.country_name == UK].beds_per_1000.mean(), ukw.doctors_per_1000.mean(), ukw.nurses_per_1000.mean(), ukw.international_recruit_pct.mean()],
    "EU": [m[m.is_eu_member == True].beds_per_1000.mean(), euw.doctors_per_1000.mean(), euw.nurses_per_1000.mean(), euw.international_recruit_pct.mean()],
    "Other high-income": [np.nan, hi.doctors_per_1000.mean(), hi.nurses_per_1000.mean(), hi.international_recruit_pct.mean()]},
    index=["Beds per 1,000", "Doctors per 1,000", "Nurses per 1,000", "International recruitment %"]).round(2)
sup.to_csv(OUT / "supply_uk_vs_eu.csv")
print(sup)

tests = pd.DataFrame(tests)
tests.to_csv(OUT / "tests_what_we_tested.csv", index=False)
pd.DataFrame(rows).to_csv(OUT / "headline_numbers.csv", index=False)
print(len(tests), "tests written")
print(tests[tests.p_value < 0.05].shape[0], "of", len(tests), "tests have p < 0.05 (expected by chance alone: about", round(0.05 * len(tests)), ")")

# %% [markdown]
# ## 7. Environmental impact
# The data dictionary has no energy, water, emissions, waste or pollution field, so environmental impact **cannot be tested**.
# Respiratory illness is a health outcome, not a measure of healthcare's environmental footprint, and is not used as a substitute.

# %%
dd = (DATA / "DATA_DICTIONARY.md").read_text(encoding="utf-8", errors="ignore").lower()
hits = [w for w in ["emission", "carbon", "energy", "water", "waste", "pollut", "procure", "supply chain", "stock"] if w in dd]
print("Environmental / waste / procurement terms found in the data dictionary:", hits or "none")
