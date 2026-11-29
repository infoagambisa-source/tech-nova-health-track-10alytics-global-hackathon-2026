# Tech Nova: Health Track dashboard (10Alytics Global Hackathon 2026)

**Team:** Tech Nova | **Member:** Philip Awenseba Agambisa | **Track:** Health | **Lens:** SDG 12, responsible use of scarce resources

> **Synthetic training scenario.** All data in this repository are simulated. Nothing here is real-world evidence.

## What this is
A seven-page Power BI dashboard that answers the five analysis areas in the challenge brief, plus a report, a 12-slide pitch deck, method notes and a short demo video.

| Dashboard page | Brief area | Question |
|---|---|---|
| 01 Acute-care shock | 1 Capacity | ICU before vs acute and by country; ED 4-hour by quarter; respiratory illness back to baseline? |
| 02 Elective recovery and spending | 2 Backlog, 3 Spending | Waits 2019 vs 2021; Nordics and Germany after 2021; UK vs EU waits and spend |
| 03 Workforce under strain | 4 Workforce | Burnout by year; vacancy vs burnout; UK vs EU vacancy; burnout after 2022 |
| 04 Long-running disease trends | 5 Chronic disease | CVD, diabetes by WHO region; cancer high vs low income; what "recorded" means |
| 05 Investigation dashboard | Extra | Spend vs ED and waits; excess mortality (association only) |
| 06 Supply and resource use | Supply availability | UK vs EU beds, doctors, nurses, international recruitment |
| 07 What was tested | Supply, wastage, procurement, environment | 94 proxy relationships; nulls reported; environmental impact cannot be tested |

Pages 08 onwards are the detail pages behind the summary pages.

## Headline findings
1. ICU occupancy rose 9.5 points (72.3% to 81.8%) in 32 of 32 countries; ED four-hour performance fell to 64.6% (2022 Q3) and is still 72.2% against 81.1% before the pandemic.
2. Elective waits rose from 9.0 to 17.0 weeks (2019 to 2021) in all 32 countries. Sweden, Norway, Denmark, Finland and Germany are back near 8.7 weeks; the UK is at 15.5 against 7.8.
3. UK health spend per person is below the EU mean every year (2024: $5,307 vs $6,126).
4. Burnout peaked in 2022 (72.3) and moves with vacancies (r = 0.58). UK vacancy is 12.9% vs 7.8% in the EU.
5. Recorded chronic disease is rising in every region; the 10-fold high-income vs low-income gap in recorded cancer reflects recording and screening as well as disease.

**Recommendation:** protect and support the clinical workforce and target the elective backlog first, before adding general spend, and collect the supply, waste and energy data needed to measure SDG 12 outcomes.

## Repository contents
| Folder | Contents |
|---|---|
| `dashboard/` | `Tech_Nova_Health_Dashboard.pbix` (open in Power BI Desktop) and a PDF export of all pages |
| `docs/` | `Tech_Nova_Analysis_Report.docx`, `Tech_Nova_Presentation.pdf`, `METHOD_NOTES.md` (every measure, filter, period and formula) |
| `images/` | PNG screenshots of dashboard pages 01-07 |
| `data/` | The supplied CSV files and data dictionary |
| `demo/` | Captioned dashboard walkthrough video |
| `verification/` | Optional Python cross-check of the headline numbers and the full list of 94 tests |

## How to open and reproduce
1. Install Power BI Desktop (free, Windows). Open `dashboard/Tech_Nova_Health_Dashboard.pbix`.
2. Model: star schema with `country`, `date` and `health_system` dimensions and `fact_health_performance` and `workforce` fact tables. If Power BI asks for the data location, point it to the CSV files in `data/`.
3. Every figure comes from DAX measures or visuals on those tables. `docs/METHOD_NOTES.md` lists the formula, filter and period for each headline number.
4. Correlations (r) can be reproduced in Power BI with Quick measure > Correlation coefficient (spend vs ED 4-hour 0.58 and spend vs waits -0.54 by country; vacancy vs burnout 0.58 by workforce record).
5. Demo video: `demo/Tech_Nova_Dashboard_Demo.mp4` (click the file, then Download or View raw)
6. Optional: `verification/analysis.py` recomputes the numbers with Python (pandas, scipy). It is a cross-check, not needed to view the dashboard. The adjusted correlations (region and year averages removed) were computed there, outside Power BI.

## Limitations
- Synthetic data. No real-world conclusions.
- No supply, waste, procurement or environmental fields exist in the data; only proxies were tested. Environmental impact cannot be tested.
- Associations are descriptive, not causal. Means are equal-weighted across fictional regions; spend is nominal USD.
- With 94 tests about 5 results below p = 0.05 are expected by chance.
