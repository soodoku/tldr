# Revisiting Poor Support

[Back to the summary](../../../summaries/85_ellwood_poor_support.md). Run scripts from this directory with Python 3, pandas, numpy, statsmodels, openpyxl and xlrd. Only aggregate data are included.

## Prosperity and generosity

[Estimates and 95% intervals](opinion.csv) · [GSS](gss.csv) · [ANES](anes_waves.csv) · [Macro data](macro.csv)

Run `python opinion.py` on the three included aggregates. Each regression gives the same weight to each survey year. The outcome is a percentage, the predictors are the US unemployment rate and annual real GDP growth in percentage points, a linear time trend and an intercept. Each cell shows the estimated change in support in percentage points per additional point of the predictor, holding the others fixed.

| Outcome | Survey years | GDP growth | Unemployment | Prior year's growth¹ |
|---|---:|---:|---:|---:|
| GSS assistance to the poor | 25 | −0.80 [−1.45, −0.15] | −0.80 [−1.98, 0.37] | +0.08 [−0.59, 0.76] |
| GSS welfare | 25 | +0.20 [−1.12, 1.51] | −0.49 [−1.85, 0.87] | +0.04 [−0.73, 0.82] |
| ANES government responsibility for jobs and living standards | 21 | −0.13 [−1.01, 0.75] | −0.07 [−1.74, 1.59] | −0.25 [−2.21, 1.71] |

¹ A separate regression lags both economic variables. Full-year values include months after interviews. Using the average over the three preceding years gives +0.38 [−0.55, 1.32] for GSS assistance. Excluding 2008, 2010, 2012 and years after 2018 gives −1.18 [−2.04, −0.33] for contemporaneous growth. The sign depends on timing even though dropping crisis years does not explain it.

GSS intervals use HAC standard errors with two survey-wave lags and a finite-sample correction. Waves are unevenly spaced. ANES uses HC3 standard errors. Both use t intervals. These exploratory intervals ignore survey design and multiple comparisons. There are few waves and no causal identification. Demand for spending depends on perceived need and existing spending as well as generosity.

### Rebuilding the inputs

- [NORC GSS](https://gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip). For release 3a, place gss7224_r3a.dta under GSS_stata and run `python extract.py`. Use the 25 years with both items in 1984–2024. a and w are the percentages saying too little on NATFAREY and NATFARE among responses 1–3 with positive WTSSPS, weighted within item and year. Different respondents received the two wordings. Survey mode changed in 2021.
- [ANES cumulative file](https://electionstudies.org/data-center/anes-time-series-cumulative-data-file/) ([copy](https://dataverse.harvard.edu/api/access/datafile/14366474), February 5, 2026 version). Save as anes.csv, run `python read.py` then `python analyze.py`. jobs is the weighted percent at 1–3 on VCF0809 among responses 1–7, 1972–2024. aid and welfare use paired valid responses on VCF0886 and VCF0894 (1 = increase, valid 1–3). Weights are positive VCF0009z. Only ten surveys have both spending questions. The extra thermometer columns in anes_waves.csv are unused.
- FRED [monthly unemployment](https://fred.stlouisfed.org/data/UNRATE) averaged over each calendar year (u) and [annual real GDP growth](https://fred.stlouisfed.org/data/A191RL1A225NBEA) (g), December 2026 vintage. The Q1 fields are unused. Revised macro data can change estimates.

## Work and poverty

[Annual estimates, 2013–24](families.csv) · [Rebuild with python families.py](families.py)

Each source column links to the Census CPS ASEC workbook. Use married-couple families with related children under 18, all races, 100% threshold, columns E–G. Census moved this population from POV-07 to POV-06 starting with income year 2021. The survey follows the income year. The published poverty rate counts cash transfers. Survey methods and coverage changed over time.

Full means at least one full-time, year-round worker. Partial means someone worked but nobody worked full-time year-round. None means nobody worked. The one_full_only row is a subset of full with no other workers. Divide each group's count by all families and its poor count by all poor families. Counts are rounded independently. Neither the number of workers nor the number of hours identifies why someone worked less.

## Government benefits

[Calendar years 1960–2025](benefits.csv). Each dollar column is in current billions. Append its column name to https://fred.stlouisfed.org/data/ for the BEA series. In order, the columns give government social benefits to persons, Medicare, Medicaid, Social Security, federal refundable credits, state and local family assistance, federal SNAP and national income. Pre-series cells are set to zero for the named programs. The last three columns divide total benefits, Medicare plus Medicaid, and the balance by national income and multiply by 100. Program examples do not exhaust the total. The totals cover all ages and disability statuses. They cannot reproduce Ellwood's narrower classification.
