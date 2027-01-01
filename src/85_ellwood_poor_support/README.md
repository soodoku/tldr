# How far could families get by saving in good years?

[Back to Poor Support](../../summaries/85_ellwood_poor_support.md#where-are-the-savings) · [Code](savings.py) · [Estimates](estimates.csv)

Take people whose family income fell short of the poverty line in the last year of a four-year panel. If their families had saved a quarter of every dollar above the line in earlier years, how many would have had enough left to cover the entire shortfall?

| Who was below the line in the final year? | 2021 | 2022 |
|---|---:|---:|
| Everyone below the line | 28.7% | 25.6% |
| At or above the line the year before | 59.2% | 56.6% |
| Below the line the year before | 7.5% | 8.9% |
| Children under 18 | 16.8% | 15.7% |
| People under 65 (including children) | 24.3% | 23.2% |
| People whose family size stayed constant | 26.8% | 22.6% |

The two prior-year groups partition the sample. The other rows overlap. In 2021, 59.1% of those below the line had also been below it the previous year. In 2022, 64.9% had.

## How much of the gap?

For the same people below the line in the final year, add up all the shortfalls, including those only partly covered. At the 25% saving rate, reserves covered 27.3% and 28.4% of the final year's gap. Across all four years, they covered 14.2% and 15.9%. Starting with zero savings means the first year's shortfall always goes uncovered. All gaps are measured in units of the family's annual poverty threshold and weighted by person. A dollar counts for more in a smaller family with a lower threshold.

## How sensitive is the result?

- Allow families to spend up to 150% of the line before saving a quarter of the rest. Coverage of the entire final-year gap falls to 21.6% and 19.9% of people. At 200%, it falls to 14.7% and 14.6%. The target for withdrawals stays at 100%.
- Both four-year panels span the pandemic. As a pre-pandemic comparison, saving a quarter of the surplus in 2017 alone would cover the full gap for 10.5% of those below the line in 2018. Use the one-year lookbacks in the CSV for comparable horizons.

## Reproduce

Run these commands in this directory. The script downloads public Stata archives from AHRQ if absent and writes estimates.csv.

```sh
python -m pip install numpy pandas
python savings.py
```

| MEPS longitudinal file | Years | People retained | Below line in last year | Of whom children |
|---|---|---:|---:|---:|
| [HC-236](https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_detail.jsp?cboPufNumber=HC-236) | 2018–21 | 6,192 | 1,174 | 263 |
| [HC-245](https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_detail.jsp?cboPufNumber=HC-245) | 2019–22 | 4,883 | 1,055 | 237 |
| [HC-210](https://meps.ahrq.gov/mepsweb/data_stats/download_data_files_detail.jsp?cboPufNumber=HC-210) | 2017–18 | 13,492 | 2,380 | 774 |

Counts are unweighted. We require participation in all rounds, positive LONGWT and valid POVCATY in every year. Percentages use LONGWT. Age is measured in the last year. Children born too late to participate in all rounds are excluded. These are descriptive estimates without sampling intervals.

## Accounting

Track each person's family income relative to that year's threshold (POVLEVY divided by 100). Start at zero. Each year save the specified fraction of income above the chosen floor. When income falls below the poverty line, spend the lesser of the balance and the gap. Never borrow. A balance of 0.2 carries forward as 20% of next year's threshold. This indexes reserves to family needs and prices. A change in who lives together can change access to savings even when family size stays constant.

Income includes cash transfers, unlike Ellwood's pretransfer measure. Some income is imputed. The exercise holds income and family circumstances fixed and allows no other claims on savings. The short window misses earlier savings. We cannot infer actual saving, spending, the share of hardship caused by undersaving, or what a decade of self-insurance could accomplish.

## CSV guide

- file, year, years identify the MEPS file, final year and number of preceding years used.
- group selects a row of the first table. entry and repeat refer only to the immediately preceding year.
- clip_loss truncates negative income at zero when true. floor and saved specify when and how much to save. The first table uses years = 3, clip_loss = True, floor = 1 and saved = 0.25.
- N and poor_n count retained people and members of the selected final-year poor subgroup. share_of_poor gives that group's weighted share of all final-year poor.
- any and full give fractions with positive reserves and enough to close the final gap, respectively. gap and cumulative_gap give fractions of aggregate shortfalls covered in the last year and over the entire selected window. All fractions run from zero to one.
