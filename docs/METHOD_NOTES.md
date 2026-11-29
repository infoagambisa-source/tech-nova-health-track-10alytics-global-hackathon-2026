# Method notes

**Synthetic data (training scenario).** All values in the supplied CSVs are simulated. Nothing here is real-world evidence.

## Conventions
- Source tables: `country`, `date`, `health_system`, `fact_health_performance` (5,936 region-quarters), `workforce` (1,484 region-years, survey = Q4). Star schema in Power BI; the same joins are reproduced in `health_track_analysis.ipynb`.
- Averages are **simple averages across fictional regions** (equal weights). EU = the 10 EU member countries in the dataset, equal-weighted. A population-weighted EU spend sensitivity check gives about $5,029 against $5,537 unweighted, so the UK-below-EU conclusion holds either way.
- Spend is **nominal USD per person** (not adjusted for inflation or purchasing power).
- Pandemic phases (from `date.pandemic_phase`): Pre-Pandemic 2018 Q1-2020 Q1; Acute 2020 Q2-2021 Q3; Recovery 2021 Q4-2022 Q4; Post 2023 Q1-2024 Q4.
- Derived formulas: ICU change = mean ICU (Acute) minus mean ICU (Pre). Wait change = mean wait 2021 minus mean wait 2019. "Similar" wait change = within 2 weeks of the median country change (definition used here). Respiratory baseline = mean of 2018-2019. Burnout change after 2022 = 2024 value minus 2022 value.

## Headline numbers: what they are and how they were computed
| Area | Headline number | Value | Measure / formula | Filter / cut | Period |
|---|---|---|---|---|---|
| 1 | ICU occupancy, pre-pandemic (%) | 72.3 | Mean of icu_occupancy_pct | pandemic_phase = Pre-Pandemic | 2018 Q1-2020 Q1 |
| 1 | ICU occupancy, acute phase (%) | 81.8 | Mean of icu_occupancy_pct | pandemic_phase = Acute Pandemic | 2020 Q2-2021 Q3 |
| 1 | ICU occupancy change (pts) | 9.5 | ICU Acute minus ICU Pre | all regions | acute minus pre |
| 1 | ICU occupancy, recovery / post (%) | 76.3 / 72.2 | Mean of icu_occupancy_pct | Recovery; Post-Pandemic | 2021 Q4-2022 Q4; 2023 Q1-2024 Q4 |
| 1 | Countries with higher ICU occupancy in acute phase | 32 of 32 | Country mean (acute) > country mean (pre) | country level | acute vs pre |
| 1 | ICU change, range across countries (pts) | 0.5 (Australia) to 19.9 (Egypt) | Country mean acute minus country mean pre | country level | acute vs pre |
| 1 | ICU change, median across countries (pts) | 9.8 | Median of the 32 country changes | country level | acute vs pre |
| 1 | ED 4-hour, pre-pandemic (%) | 81.1 | Mean of ed_4hr_pct | Pre-Pandemic | 2018 Q1-2020 Q1 |
| 1 | ED 4-hour, lowest quarter (%) | 64.6 (2022 Q3) | Quarterly mean of ed_4hr_pct across all regions | all regions | all quarters |
| 1 | ED 4-hour, 2024 Q4 (%) | 72.2 | Quarterly mean of ed_4hr_pct | all regions | 2024 Q4 |
| 1 | ED 4-hour, biggest single-quarter drop (pts) | -4.6 (2021 Q4) | Quarter-on-quarter change in the quarterly mean | all regions | all quarters |
| 1 | Countries with ED 4-hour below the pre-pandemic baseline in 2024 Q4 | 32 of 32 | country mean 2024 Q4 < country mean Pre-Pandemic | country level | 2024 Q4 |
| 1 | Respiratory illness baseline (%) | 8.85 | Mean of respiratory_illness_pct | years 2018-2019 | 2018-2019 |
| 1 | Respiratory illness peak (%) | 11.2 (2021 Q1) | Quarterly mean across all regions | all regions | all quarters |
| 1 | Respiratory illness first quarter back at baseline after the peak | 2023 Q1 | First quarter after the peak with quarterly mean <= baseline + 0.05 | all regions | after peak |
| 2 | Elective wait 2019 -> 2021, overall (weeks) | 9.0 -> 17.0 | Mean of elective_wait_weeks | all regions | 2019; 2021 |
| 2 | Countries with a higher wait in 2021 than 2019 | 32 of 32 | Country mean 2021 minus country mean 2019 > 0 | country level | 2019 vs 2021 |
| 2 | Wait change, range (weeks) | 1.2 (New Zealand) to 21.6 (France) | Country change 2019 -> 2021 | country level | 2019 vs 2021 |
| 2 | Countries within 2 weeks of the median rise | 13 of 32 (median 7.8) | /country change - median change/ <= 2 weeks (definition used here for 'similar') | country level | 2019 vs 2021 |
| 2 | Nordic countries + Germany wait: 2019 / 2021 / 2024 (weeks) | 8.5 / 15.8 / 8.7 | Mean of elective_wait_weeks | Sweden, Norway, Denmark, Finland, Germany | by year; quarterly view from 2021 Q4 |
| 2 | UK elective wait 2019 -> 2024 (weeks) | 7.8 -> 15.5 | Mean of elective_wait_weeks | United Kingdom regions | 2019; 2024 |
| 2 | EU elective wait 2019 -> 2024 (weeks) | 8.9 -> 11.5 | Equal mean of EU regions | is_eu_member = TRUE | 2019; 2024 |
| 3 | UK spend per person, 2018-2024 mean (USD) | 4,781 | Mean of health_spend_per_capita_usd | United Kingdom | 2018-2024 |
| 3 | EU spend per person, 2018-2024 mean (USD) | 5,537 | Equal mean of EU regions (not population-weighted) | is_eu_member = TRUE | 2018-2024 |
| 3 | UK / EU spend per person, 2024 (USD) | 5,307 / 6,126 | Mean by year | UK; EU | 2024 |
| 3 | UK minus EU spend, 2024 (USD) | -820 | UK mean minus EU mean | UK; EU | 2024 |
| 3 | Years in which UK spend is below the EU mean | 7 of 7 | UK mean < EU mean by year | UK; EU | 2018-2024 |
| 4 | Burnout index peak | 72.3 (2022) | Mean of burnout_index by survey_year | all regions | 2018-2024 |
| 4 | Burnout index 2018 / 2024 | 58.1 / 63.7 | Mean by year | all regions | 2018; 2024 |
| 4 | Vacancy vs burnout, Pearson r | 0.58 (n=1484) | Pearson r over region-year observations | all regions, all years (descriptive only) | 2018-2024 |
| 4 | UK vs EU vacancy rate, 2018-2024 mean (%) | 12.9 vs 7.8 | Mean of vacancy_rate_pct | UK; EU | 2018-2024 |
| 4 | UK vs EU vacancy rate, 2022 (%) | 16.7 vs 9.7 | Mean of vacancy_rate_pct | UK; EU | 2022 |
| 4 | Burnout 2022 -> 2024, UK | 74.1 -> 69.9 (-4.2) | Mean of burnout_index | United Kingdom | 2022; 2024 |
| 4 | Burnout 2022 -> 2024, other high-income | 72.2 -> 63.4 (-8.8) | Mean of burnout_index | income_group = High income, excluding UK (18 countries) | 2022; 2024 |
| 5 | Cardiovascular, highest region 2018 -> 2024 (%) | European Region: 10.3 -> 11.2 | Mean of cardiovascular_prevalence_pct (crude, all-age) | by WHO region | 2018; 2024 |
| 5 | Cardiovascular, regions rising 2018 -> 2024 | 6 of 6 | 2024 mean > 2018 mean | by WHO region | 2018; 2024 |
| 5 | Diabetes, highest region 2018 -> 2024 (%) | Eastern Mediterranean Region: 20.8 -> 21.5 | Mean of diabetes_prevalence_pct (age-adjusted, adults 20-79) | by WHO region | 2018; 2024 |
| 5 | Diabetes, regions rising 2018 -> 2024 | 6 of 6 | 2024 mean > 2018 mean | by WHO region | 2018; 2024 |
| 5 | Recorded cancer incidence per 100k, high income 2018 -> 2024 | 664.9 -> 688.5 | Mean of cancer_incidence_per_100k (crude, all-age) | income_group = High income | 2018; 2024 |
| 5 | Recorded cancer incidence per 100k, low income 2018 -> 2024 | 77.1 -> 68.5 | Mean of cancer_incidence_per_100k (crude, all-age) | income_group = Low income | 2018; 2024 |
| 5 | High-income / low-income recorded cancer ratio, 2024 | 10.1 | Ratio of the two means | High vs Low income | 2024 |
| Extra | Excess mortality per 100k per quarter, by phase | 0.1 / 22.5 / 19.8 / 10.3 | Mean of excess_mortality_per_100k | Pre / Acute / Recovery / Post | by phase |
| Extra | Length of stay range across years (days) | 7.31 to 7.35 | Mean of avg_length_of_stay_days by year | all regions | 2018-2024 |
| Extra | 30-day readmission range across years (%) | 13.20 to 13.30 | Mean of readmission_30d_pct by year | all regions | 2018-2024 |
| Extra | Spend growth 2018 -> 2024 across countries (%) | 21.5 to 25.6 | 2024 mean / 2018 mean - 1 per country (nominal USD) | country level | 2018 vs 2024 |
| Extra | Countries where ED 4-hour fell 2018 -> 2024 | 32 of 32 (range -15.2 to -5.9 pts) | 2024 mean minus 2018 mean per country | country level | 2018 vs 2024 |

## What was tested: supply availability, wastage and procurement proxies
The dataset has **no** direct measures of supply stock-outs, waste, procurement or environmental impact (the data dictionary contains none of those terms). The proxy measures available were therefore tested whether the available proxy measures move together, using a test list fixed in advance, and report nulls as findings.

Cuts used: (1) country means, all 32 countries; (2) country means, 19 high-income countries only, to see whether a pattern is only the rich-poor gap; (3) region-year observations (n = 1,484) with each region's own mean and each year's mean removed, so the shared pandemic timeline cannot create a pattern. Raw region-year results and 94 tests in total are in `outputs/tests_what_we_tested.csv`.

Reading the table: with n = 1,484 even a tiny correlation is statistically significant, so judge by the **Strength** column (effect size), not by p alone. With 94 tests, about 5 p-values below 0.05 are expected by chance.

### Summary in plain language
| Topic | Measure in the data | Exploratory result | What can be said |
|---|---|---|---|
| Supply availability and capacity | Beds, doctors, nurses per 1,000; international recruitment; vacancy | UK has 2.40 beds per 1,000 vs 4.04 for the EU; doctors 2.98 vs 4.18; nurses 8.49 vs 10.54; international recruitment 30.0% vs 13.3%. Across 32 countries beds vs ED 4-hour: r = 0.33 (rho = 0.55, p = 0.06); among 19 high-income countries r = -0.26. International recruitment vs vacancy: r = -0.21 (p = 0.26); after removing region and year effects r = -0.01. | UK supply is thin relative to the EU and the UK leans heavily on recruitment, yet shows higher vacancies. The beds-ED pattern comes from income differences, not beds themselves. Beds are a capacity measure, not a measure of medicines or supplies in stock. |
| Waste-related operational proxies | Length of stay, 30-day readmissions | Length of stay is 7.31-7.35 days and readmissions 13.2-13.3% in every year and phase. Length of stay vs readmissions r = 0.24; vs waits r = -0.08; spend vs readmissions r = -0.08. Length of stay tracks beds (r = 0.90). | Little evidence of a pattern. These are not measures of waste: the data cannot say whether a stay or readmission was avoidable. |
| Procurement-related: spending and access | Spend per person; ED 4-hour; elective waits | Across 32 countries spend vs ED r = 0.58, vs waits r = -0.54. Among 19 high-income countries spend vs ED r = -0.02, vs waits r = -0.40 (p = 0.09). Spend rose 21.5-25.6% in every country 2018-2024 while ED 4-hour fell in all 32 (-5.9 to -15.2 pts); spend growth vs ED change r = 0.19 (p = 0.30, not significant). | Richer countries do better on access, but the link disappears among high-income countries, and extra spending did not coincide with recovery. Not evidence that spending caused or failed to cause access. Total health spend is not procurement spend. Low variation in spend growth limits this test. |
| Staff pressure and service access | Vacancy and burnout vs ED, waits, ICU | Raw region-year: vacancy vs ED r = -0.43, vs waits r = 0.30. After removing region and year effects: about 0.00 and 0.08. Vacancy vs burnout: r = 0.58 raw and 0.50 after removing region and year effects. | Strain and access deteriorated at the same time in every region, but regions with more strain than their peers in the same year did not have worse access. Vacancy vs burnout is the one robust workforce relationship. No causal claim. |
| Environmental impact | None | Cannot test. | No energy, water, emissions, waste or pollution measures exist. Respiratory illness is a health outcome, not a measure of healthcare's environmental footprint. |

### Full test list (country level and adjusted region-year cuts)
| Topic | Measure A | Measure B | Cut | n | Pearson r | Spearman rho | p | Strength |
|---|---|---|---|---|---|---|---|---|
| Supply | Beds per 1,000 | ED 4-hour % | Country level, all 32 | 32 | 0.33 | 0.55 | 0.0643 | weak |
| Supply | Beds per 1,000 | ED 4-hour % | Country level, 19 high-income | 19 | -0.26 | -0.16 | 0.2782 | weak |
| Supply | Beds per 1,000 | Elective wait | Country level, all 32 | 32 | -0.12 | -0.22 | 0.5292 | very weak / none |
| Supply | Beds per 1,000 | Elective wait | Country level, 19 high-income | 19 | 0.23 | 0.34 | 0.3423 | weak |
| Supply | Beds per 1,000 | ICU occupancy % | Country level, all 32 | 32 | 0.25 | 0.39 | 0.1637 | weak |
| Supply | Beds per 1,000 | ICU occupancy % | Country level, 19 high-income | 19 | -0.17 | -0.12 | 0.4759 | very weak / none |
| Supply | Doctors per 1,000 | Elective wait | Country level, all 32 | 32 | -0.42 | -0.44 | 0.0179 | moderate |
| Supply | Doctors per 1,000 | Elective wait | Country level, 19 high-income | 19 | -0.04 | -0.07 | 0.8627 | very weak / none |
| Supply | Nurses per 1,000 | ED 4-hour % | Country level, all 32 | 32 | 0.65 | 0.61 | 0.0 | strong |
| Supply | Nurses per 1,000 | ED 4-hour % | Country level, 19 high-income | 19 | 0.17 | 0.14 | 0.4968 | very weak / none |
| Supply | Doctors per 1,000 | Vacancy rate % | Country level, all 32 | 32 | -0.59 | -0.65 | 0.0004 | moderate |
| Supply | Doctors per 1,000 | Vacancy rate % | Country level, 19 high-income | 19 | -0.2 | -0.08 | 0.4035 | weak |
| Supply | Nurses per 1,000 | Vacancy rate % | Country level, all 32 | 32 | -0.56 | -0.53 | 0.0008 | moderate |
| Supply | Nurses per 1,000 | Vacancy rate % | Country level, 19 high-income | 19 | -0.0 | 0.34 | 0.9896 | very weak / none |
| Supply | International recruitment % | Vacancy rate % | Country level, all 32 | 32 | -0.21 | -0.17 | 0.2597 | weak |
| Supply | International recruitment % | Vacancy rate % | Country level, 19 high-income | 19 | 0.25 | 0.3 | 0.3026 | weak |
| Supply | International recruitment % | Burnout index | Country level, all 32 | 32 | 0.23 | 0.25 | 0.2054 | weak |
| Supply | International recruitment % | Burnout index | Country level, 19 high-income | 19 | 0.3 | 0.37 | 0.2147 | weak |
| Supply | Doctors per 1,000 | Burnout index | Country level, all 32 | 32 | 0.25 | 0.28 | 0.1739 | weak |
| Supply | Doctors per 1,000 | Burnout index | Country level, 19 high-income | 19 | 0.13 | 0.11 | 0.59 | very weak / none |
| Wastage proxy | Length of stay | 30-day readmissions | Country level, all 32 | 32 | 0.24 | 0.22 | 0.1833 | weak |
| Wastage proxy | Length of stay | 30-day readmissions | Country level, 19 high-income | 19 | 0.22 | 0.09 | 0.3611 | weak |
| Wastage proxy | Length of stay | Elective wait | Country level, all 32 | 32 | -0.08 | -0.21 | 0.6781 | very weak / none |
| Wastage proxy | Length of stay | Elective wait | Country level, 19 high-income | 19 | 0.26 | 0.38 | 0.274 | weak |
| Wastage proxy | Length of stay | ED 4-hour % | Country level, all 32 | 32 | 0.26 | 0.39 | 0.1485 | weak |
| Wastage proxy | Length of stay | ED 4-hour % | Country level, 19 high-income | 19 | -0.07 | 0.15 | 0.7674 | very weak / none |
| Wastage proxy | 30-day readmissions | ED 4-hour % | Country level, all 32 | 32 | -0.08 | -0.09 | 0.6575 | very weak / none |
| Wastage proxy | 30-day readmissions | ED 4-hour % | Country level, 19 high-income | 19 | 0.03 | 0.03 | 0.9175 | very weak / none |
| Wastage proxy | 30-day readmissions | Elective wait | Country level, all 32 | 32 | -0.06 | -0.01 | 0.7557 | very weak / none |
| Wastage proxy | 30-day readmissions | Elective wait | Country level, 19 high-income | 19 | 0.36 | 0.32 | 0.1297 | weak |
| Wastage proxy | 30-day readmissions | Burnout index | Country level, all 32 | 32 | -0.11 | -0.18 | 0.5637 | very weak / none |
| Wastage proxy | 30-day readmissions | Burnout index | Country level, 19 high-income | 19 | -0.39 | -0.33 | 0.1004 | weak |
| Wastage proxy | Length of stay | Beds per 1,000 | Country level, all 32 | 32 | 0.9 | 0.71 | 0.0 | strong |
| Wastage proxy | Length of stay | Beds per 1,000 | Country level, 19 high-income | 19 | 0.9 | 0.61 | 0.0 | strong |
| Procurement proxy | Health spend per person | ED 4-hour % | Country level, all 32 | 32 | 0.58 | 0.56 | 0.0005 | moderate |
| Procurement proxy | Health spend per person | ED 4-hour % | Country level, 19 high-income | 19 | -0.02 | -0.18 | 0.9243 | very weak / none |
| Procurement proxy | Health spend per person | Elective wait | Country level, all 32 | 32 | -0.54 | -0.55 | 0.0014 | moderate |
| Procurement proxy | Health spend per person | Elective wait | Country level, 19 high-income | 19 | -0.4 | -0.43 | 0.0938 | weak |
| Procurement proxy | Health spend per person | Length of stay | Country level, all 32 | 32 | 0.15 | 0.36 | 0.3971 | very weak / none |
| Procurement proxy | Health spend per person | Length of stay | Country level, 19 high-income | 19 | -0.46 | -0.53 | 0.0463 | moderate |
| Procurement proxy | Health spend per person | 30-day readmissions | Country level, all 32 | 32 | -0.08 | -0.03 | 0.6485 | very weak / none |
| Procurement proxy | Health spend per person | 30-day readmissions | Country level, 19 high-income | 19 | -0.19 | 0.01 | 0.4382 | very weak / none |
| Procurement proxy | Health spend per person | ICU occupancy % | Country level, all 32 | 32 | 0.32 | 0.37 | 0.0773 | weak |
| Procurement proxy | Health spend per person | ICU occupancy % | Country level, 19 high-income | 19 | -0.49 | -0.49 | 0.0344 | moderate |
| Procurement proxy | Health spend per person | Mortality per 1,000 | Country level, all 32 | 32 | 0.33 | 0.45 | 0.0633 | weak |
| Procurement proxy | Health spend per person | Mortality per 1,000 | Country level, 19 high-income | 19 | -0.07 | -0.09 | 0.787 | very weak / none |
| Procurement proxy | Health spend per person | Vacancy rate % | Country level, all 32 | 32 | -0.58 | -0.65 | 0.0005 | moderate |
| Procurement proxy | Health spend per person | Vacancy rate % | Country level, 19 high-income | 19 | -0.13 | 0.01 | 0.594 | very weak / none |
| Procurement proxy | Health spend per person | Burnout index | Country level, all 32 | 32 | 0.21 | 0.31 | 0.2501 | weak |
| Procurement proxy | Health spend per person | Burnout index | Country level, 19 high-income | 19 | 0.23 | 0.27 | 0.3511 | weak |
| Procurement proxy | Health spend per person | Doctors per 1,000 | Country level, all 32 | 32 | 0.78 | 0.86 | 0.0 | strong |
| Procurement proxy | Health spend per person | Doctors per 1,000 | Country level, 19 high-income | 19 | 0.2 | 0.42 | 0.4153 | very weak / none |
| Procurement proxy | Health spend per person | Beds per 1,000 | Country level, all 32 | 32 | 0.34 | 0.65 | 0.0547 | weak |
| Procurement proxy | Health spend per person | Beds per 1,000 | Country level, 19 high-income | 19 | -0.27 | -0.12 | 0.2722 | weak |
| Staff pressure | Vacancy rate % | ED 4-hour % | Region-year, region and year effects removed | 1484 | -0.0 | -0.01 | 0.9675 | very weak / none |
| Staff pressure | Vacancy rate % | Elective wait | Region-year, region and year effects removed | 1484 | 0.08 | 0.08 | 0.0019 | very weak / none |
| Staff pressure | Vacancy rate % | ICU occupancy % | Region-year, region and year effects removed | 1484 | 0.0 | 0.0 | 0.9758 | very weak / none |
| Staff pressure | Vacancy rate % | Mortality per 1,000 | Region-year, region and year effects removed | 1484 | -0.06 | -0.05 | 0.0168 | very weak / none |
| Staff pressure | Vacancy rate % | 30-day readmissions | Region-year, region and year effects removed | 1484 | -0.05 | -0.04 | 0.0543 | very weak / none |
| Staff pressure | Burnout index | ED 4-hour % | Region-year, region and year effects removed | 1484 | 0.03 | -0.0 | 0.3172 | very weak / none |
| Staff pressure | Burnout index | Elective wait | Region-year, region and year effects removed | 1484 | 0.05 | 0.05 | 0.0588 | very weak / none |
| Staff pressure | Burnout index | ICU occupancy % | Region-year, region and year effects removed | 1484 | 0.0 | -0.0 | 0.964 | very weak / none |
| Staff pressure | Vacancy rate % | Burnout index | Region-year, region and year effects removed | 1484 | 0.5 | 0.51 | 0.0 | moderate |
| Supply | Doctors per 1,000 | Elective wait | Region-year, region and year effects removed | 1484 | -0.02 | -0.01 | 0.5 | very weak / none |
| Supply | Nurses per 1,000 | ED 4-hour % | Region-year, region and year effects removed | 1484 | 0.01 | 0.01 | 0.5795 | very weak / none |
| Supply | Nurses per 1,000 | Vacancy rate % | Region-year, region and year effects removed | 1484 | 0.03 | 0.02 | 0.228 | very weak / none |
| Supply | International recruitment % | Vacancy rate % | Region-year, region and year effects removed | 1484 | -0.01 | -0.01 | 0.6958 | very weak / none |
| Supply | Beds per 1,000 | ED 4-hour % | Region-year, region and year effects removed | 1484 | 0.09 | 0.05 | 0.0008 | very weak / none |
| Wastage proxy | Length of stay | Elective wait | Region-year, region and year effects removed | 1484 | -0.0 | -0.01 | 0.9535 | very weak / none |
| Wastage proxy | 30-day readmissions | ED 4-hour % | Region-year, region and year effects removed | 1484 | 0.03 | 0.04 | 0.2056 | very weak / none |
| Procurement proxy | Health spend per person | ED 4-hour % | Region-year, region and year effects removed | 1484 | 0.08 | 0.07 | 0.0019 | very weak / none |
| Procurement proxy | Health spend per person | Elective wait | Region-year, region and year effects removed | 1484 | -0.1 | -0.15 | 0.0001 | very weak / none |
| Procurement proxy | Health spend per person | Vacancy rate % | Region-year, region and year effects removed | 1484 | -0.05 | -0.04 | 0.0548 | very weak / none |
| Procurement proxy | Spend growth 2018-24 % | Change in ED 4-hour (pts) | Country level, all 32 | 32 | 0.19 | 0.15 | 0.2979 | very weak / none |
| Procurement proxy | Spend growth 2018-24 % | Change in elective wait (weeks) | Country level, all 32 | 32 | -0.08 | -0.15 | 0.6492 | very weak / none |

## Limitations
- Synthetic, fictional regions; not evidence about any real health system.
- Equal-weighted averages; not population-weighted (except the sensitivity check above).
- All associations are descriptive. No causal claims are made.
- CVD and cancer rates are crude all-age rates (older populations appear higher); diabetes is age-adjusted. "Recorded" values depend on screening and diagnosis capacity.
