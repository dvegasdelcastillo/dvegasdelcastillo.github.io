# Codebook

One row per variable in `data/clean/`. Update it in the same commit as the data.

| File | Variable | Type | Unit | Description | Source ID | Source URL | Transformation |
|---|---|---|---|---|---|---|---|
| `peru_mef_canon_department_month_2012-2026.csv` | department | text |  | Department; "All Peru" is the national total | S2 | README | Sum over municipalities |
| `peru_mef_canon_department_month_2012-2026.csv` | year, month | integer |  | Year and month of the credit | S2 | README |  |
| `peru_mef_canon_department_month_2012-2026.csv` | million_soles | number | S/ million, current | Mining canon credited | S2 | README | Sum |
| `peru_mef_canon_department_month_2012-2026.csv` | share_year | number | % | Share of the canon credited that year | S2 | README | Month over year |
| `peru_mef_canon_district_2012-2026.csv` | geo_code | text |  | Six-digit district code (ubigeo) | S2 | README |  |
| `peru_mef_canon_district_2012-2026.csv` | canon_pc | number | S/ per person, current | Mining canon credited in the year per inhabitant | S2, S3 | README | Population fixed in 2018, or first year available |
| `peru_mef_cumulative_response_2014-2025.csv` | period | text |  | 2014–2018 or 2019–2025 | S1, S2 | README |  |
| `peru_mef_cumulative_response_2014-2025.csv` | measure | text |  | All investment, or investment paid with rubro 18 (canon and royalties) | S1 | README |  |
| `peru_mef_cumulative_response_2014-2025.csv` | month | integer |  | Month up to which investment is added | S1 | README |  |
| `peru_mef_cumulative_response_2014-2025.csv` | soles, low, high | number | soles per sol | Estimate and 95% interval | S1, S2 | README | Municipality and year fixed effects; controls for canon of the two previous years, mining royalties, and oil, gas, hydropower and customs transfers (same year and two previous); errors clustered by department |
| `peru_mef_timing_by_dependence_2012-2025.csv` | canon_weight | text |  | Canon as a share of 2012–2018 investment | S1, S2 | README | Fixed before the 2019 change |
| `peru_mef_timing_by_dependence_2012-2025.csv` | part | text |  | Last quarter, December, or January to June | S1 | README |  |
| `peru_mef_timing_by_dependence_2012-2025.csv` | share | number | % | Share of the investment of the year | S1 | README | Sum in soles within the group |
| `peru_mef_timing_by_dependence_2012-2025.csv` | municipalities | integer |  | Municipalities in the group | S1 | README |  |
| `peru_england_investment_by_quarter_2022-2025.csv` | country, group | text |  | Country and group of local governments | S1, S5, S6 | README |  |
| `peru_england_investment_by_quarter_2022-2025.csv` | fiscal_year, quarter | text |  | January–December in Peru; April–March in England | S1, S5 | README |  |
| `peru_england_investment_by_quarter_2022-2025.csv` | share | number | % | Share of the investment of the fiscal year | S1, S5 | README | England Q4 is the year-end total minus Q1–Q3 |
| `peru_england_investment_by_quarter_2022-2025.csv` | governments | integer |  | Local governments in the group | S1, S5 | README |  |
| `england_mhclg_first_efs_by_reserves_2020-2026.csv` | lag | integer | financial years | Years between the reserves and the EFS decision | S4, S6 | README |  |
| `england_mhclg_first_efs_by_reserves_2020-2026.csv` | quartile | text |  | Quartile of reserves over net spending, within each year | S4 | README |  |
| `england_mhclg_first_efs_by_reserves_2020-2026.csv` | rate, low, high | number | % per year | First-time EFS over council-years, with 95% Wilson interval | S4, S6 | README | Councils leave after their first EFS; withdrawn requests are not counted |
| `england_mhclg_first_efs_by_reserves_2020-2026.csv` | first_efs, council_years | integer |  | Numerator and denominator of the rate | S4, S6 | README |  |
| `england_mhclg_first_efs_by_reserves_2020-2026.csv` | median_reserves | number | % of net spending | Median reserves in the quartile | S4 | README |  |
| `data/raw/t1/efs_all.csv` | fy | text |  | Financial year of the EFS decision | S6 | README | Year of the page, except decisions added later to the page of a past year |
| `data/raw/t1/efs_all.csv` | la, k | text |  | Authority as written on the page; simplified name used to match other files | S6 | README | Lower case, without words such as "council" |
| `data/raw/t1/efs_all.csv` | txt | text |  | Text of the decision; " \| " marks a line break | S6 | README | None |
| `data/raw/t1/efs_all.csv` | m | number | £ million | First amount in the text | S6 | README | Not used in the figures |
| `data/raw/t1/efs_all.csv` | section | text |  | Heading above the table; empty for the main table | S6 | README | None |
| `data/raw/t1/efs_all.csv` | page_year, url, scraped_on | text |  | Page of origin and date of reading | S6 | README | None |
