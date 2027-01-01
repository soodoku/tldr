"""Run with Python, pandas, openpyxl and xlrd. Census counts are in thousands."""
from pathlib import Path
from urllib.request import urlretrieve
import pandas as pd

rows = []
for year in range(2013, 2025):
    table = "07" if year <= 2020 else "06"
    suffix = "xls" if year <= 2018 else "xlsx"
    url = (f"https://www2.census.gov/programs-surveys/cps/tables/pov-{table}/"
           f"{year+1}/pov{table}_100_1.{suffix}")
    path = Path(("old" if table == "07" else "") + f"{year+1}.{suffix}")
    if not path.exists():
        urlretrieve(url, path)
    d = pd.read_excel(path, header=None)
    assert str(year) in d.iloc[1, 0] and "Related Children" in d.iloc[1, 0]
    assert d[4].astype(str).str.contains("Married-couple").any()
    def get(label):
        return d.loc[d[0].astype(str).str.contains(label, case=False), [4,5,6]].iloc[0]
    total, poor, _ = get("families, total")
    for group, label in [("all", "families, total"), ("full", "at least one member who worked FTYR"),
                         ("partial", "at least one part-time or part-year worker"),
                         ("none", "families with no workers"), ("one_full_only", "one FTYR and no part-time")]:
        n, count, rate = get(label)
        rows.append([year, group, n, count, 100*n/total, rate, 100*count/poor, url])
df = pd.DataFrame(rows, columns="year group families_thousands poor_thousands pct_all pct_poor_within pct_of_poor source".split())
df.to_csv("families.csv", index=False, float_format="%.2f")
print(df[df.group.eq("full")].iloc[:,:7].round(2).to_string(index=False))
print(df.tail().iloc[:,:7].round(2).to_string(index=False))
