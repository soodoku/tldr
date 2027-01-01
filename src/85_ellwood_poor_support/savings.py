"""Saving before a low-income year. Run with Python 3, pandas and numpy."""

from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd


def simulate(incomes, rate, floor):
    """Rows are people. One unit buys a year at the family's poverty line."""
    balance = np.zeros(len(incomes))
    covered = np.zeros(len(incomes))
    for income in incomes.T:
        draw = np.minimum(balance, np.maximum(1 - income, 0))
        covered += draw
        balance -= draw
        balance += rate * np.maximum(income - floor, 0)
    return balance, covered


def panel(file, last, years):
    name = Path(f"h{file}dta.zip")
    if not name.exists():
        url = f"https://meps.ahrq.gov/mepsweb/data_files/pufs/h{file}/{name}"
        urlretrieve(url, name)
    rounds = f"ALL{years * 2 + 1}RDS"
    age = f"AGEY{years}X"
    level, category, size = [
        [f"{prefix}{i+1}" for i in range(years)]
        for prefix in ("POVLEVY", "POVCATY", "FAMSY")
    ]
    cols = [rounds, age, "LONGWT"] + level + category + size
    d = pd.read_stata(name, columns=cols, convert_categoricals=False)
    d = d[(d[rounds] == 1) & (d.LONGWT > 0) & (d[category] > 0).all(axis=1)]
    raw = d[level].to_numpy(dtype=float) / 100
    assert np.isfinite(raw).all()
    w = d.LONGWT.to_numpy()
    poor = raw[:, -1] < 1
    groups = {
        "all": poor,
        "children": poor & d[age].between(0, 17).to_numpy(),
        "under65": poor & d[age].between(0, 64).to_numpy(),
        "same_size": poor & (d[size].nunique(axis=1).to_numpy() == 1),
        "entry": poor & (raw[:, -2] >= 1),
        "repeat": poor & (raw[:, -2] < 1),
    }
    for clip in (True, False):
        y = raw.clip(min=0) if clip else raw
        gap = 1 - y[:, -1]
        for lookback in sorted({1, years - 1}):
            path = y[:, -lookback - 1:]
            for floor in (1, 1.25, 1.5, 2):
                previous = np.zeros(len(y))
                for rate in (0.1, 0.25, 0.5, 1):
                    b, prior_draws = simulate(path[:, :-1], rate, floor)
                    total_gap = np.maximum(1 - path, 0).sum(axis=1)
                    assert (b >= previous - 1e-10).all()
                    previous = b
                    for group, mask in groups.items():
                        weights = w[mask]
                        covered = np.minimum(b[mask], gap[mask])
                        yield dict(
                            file=file, year=last, years=lookback, group=group,
                            clip_loss=clip, floor=floor, saved=rate,
                            N=len(d), poor_n=mask.sum(),
                            share_of_poor=weights.sum() / w[poor].sum(),
                            any=np.average(b[mask] > 0, weights=weights),
                            full=np.average(b[mask] >= gap[mask], weights=weights),
                            cumulative_gap=(weights @ (prior_draws[mask] + covered))
                            / (weights @ total_gap[mask]),
                            gap=(weights @ covered) / (weights @ gap[mask]),
                        )


if __name__ == "__main__":
    # A prior deficit exhausts reserves. A later surplus can rebuild them.
    paths = np.array([[2, 0, 1, 0], [2, 0, 2, 0], [2, 1, 2, 0]])
    np.testing.assert_allclose(simulate(paths[:, :-1], 0.25, 1)[0], [0, 0.25, 0.5])
    np.testing.assert_allclose(simulate(paths, 0.25, 1)[1], [0.25, 0.5, 0.5])
    panels = [(236, 2021, 4), (245, 2022, 4), (210, 2018, 2)]
    out = pd.DataFrame(row for args in panels for row in panel(*args))
    assert (out.full <= out["any"]).all()
    assert out.cumulative_gap.between(0, 1 + 1e-10).all()
    out.to_csv("estimates.csv", index=False, float_format="%.8f")
    print(out.query("years == 3 and floor == 1 and clip_loss and saved == 0.25"))
