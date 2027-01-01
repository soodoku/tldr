"""From weighted survey shares and annual macro data to the estimates in Poor Support."""
import pandas as pd
import statsmodels.api as sm

macro = pd.read_csv("macro.csv", index_col="year")[["u", "g"]]
surveys = {"GSS": pd.read_csv("gss.csv", index_col="year")[["a", "w"]].dropna(),
           "ANES": pd.read_csv("anes_waves.csv", index_col="year")[["jobs", "aid", "welfare"]]}
rows = []
for name, survey in surveys.items():
    for timing, econ in [("same", macro), ("prior", macro.shift()),
                         ("prior3", macro.shift().rolling(3).mean())]:
        for outcome in survey:
            d = survey[[outcome]].join(econ).dropna()
            d["trend"] = d.index - 2000
            samples = {"all": d}
            if name == "GSS":
                samples["pre2020"] = d.loc[:2018]
                samples["omit_crises"] = d.loc[:2018].drop([2008, 2010, 2012])
            for sample, frame in samples.items():
                x = sm.add_constant(frame[["u", "g", "trend"]])
                fit = sm.OLS(frame[outcome], x)
                if name == "GSS":
                    result = fit.fit(cov_type="HAC", cov_kwds={"maxlags": 2, "use_correction": True}, use_t=True)
                else:
                    result = fit.fit(cov_type="HC3", use_t=True)
                for k in ["g", "u"]:
                    rows.append([name, outcome, timing, sample, len(frame), k, result.params[k],
                                 *result.conf_int().loc[k]])
out = pd.DataFrame(rows, columns="survey outcome timing sample n predictor estimate lower95 upper95".split())
out.to_csv("opinion.csv", index=False, float_format="%.5f")
