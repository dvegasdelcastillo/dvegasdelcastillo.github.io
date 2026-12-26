"""CC10 machine learning: which districts will invest more next year?

Question. Among Peruvian districts that receive mining canon, can we tell in
advance which ones will invest more than the year before? The forecast of
interest is 2027, the first year of the mayors elected in 2026. Investment
fell in the three previous first years (2015, 2019, 2023), so the models learn
from changes of mayor only.

Design. Two supervised classifiers (logistic regression and random forest) with
standardised inputs. Trained on 2014-2015 and 2018-2019; tested on 2022-2023,
which they never see. They are compared with a rule that uses one number: the
share of the investment budget spent by November.

All inputs stop in November, so that the forecast for 2027 uses the same
information for 2026 (December 2026 was not complete when the data were read).

Data: MEF open data (monthly spending, canon and budget) and INEI population,
the municipal panel of the project (data/raw/t1). Soles are current.

Output, in data/portfolio/cc10:
    ml_groups.csv         share that invested more in 2023, by predicted group (chart)
    ml_forecast_2027.csv  probability of investing more in 2027, by district
    ml_summary.json       sample sizes, accuracy, coefficients, checks

Runs from the repository, or in Colab with notebooks/portfolio/cc10_machine_learning.ipynb.
AI-assisted: Claude (Anthropic), 2026-12-25 (code only).
"""

# %% Setup
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 434
MIN_CANON = 10                 # soles per person: districts that do receive canon
TRAIN, TEST, NOW = [2014, 2018], 2022, 2026   # last year of each mayor's term
RAW = "https://raw.githubusercontent.com/dvegasdelcastillo/dvegasdelcastillo.github.io/main/"
ROOT = Path(__file__).resolve().parents[2] if "__file__" in globals() else Path(".")
OUT = ROOT / "data" / "portfolio" / "cc10"


def source(path):
    """Local file when run inside the repository, GitHub copy otherwise (Colab)."""
    local = ROOT / path
    return local if local.exists() else RAW + path


# %% 1. One row per district and year
panel = pd.read_csv(source("data/raw/t1/panel.csv.gz"), dtype={"ub": str})
budget = pd.read_csv(source("data/raw/t1/ppto.csv"), dtype={"ub": str})
budget = (budget[budget.CATEGORIA_GASTO == 6].groupby(["ub", "ANO"]).MONTO_PIM.sum()
          .rename("budget").rename_axis(["ub", "ano"]))

year = panel.groupby(["ub", "ano"]).agg(inv=("cap", "sum"), canon=("canon", "sum"), pop=("pob", "mean"))
to_nov = panel[panel.mes <= 11].groupby(["ub", "ano"]).agg(inv_nov=("cap", "sum"), inv_canon=("cap18", "sum"))
d = year.join(to_nov).join(budget).reset_index()
d = d[d["pop"] > 0].sort_values(["ub", "ano"])

by = d.groupby("ub")
past = by.inv_nov.transform(lambda s: s.shift(1).rolling(3, min_periods=2).mean())  # average of the 3 previous years
canon_pc, canon_before = d.canon / d["pop"], by.canon.shift(1) / d["pop"]
d["canon_pc"] = canon_pc

FEATURES = {
    "spent": "Share of the investment budget spent by November",
    "vs_past": "Investment compared with its own last three years (log)",
    "inv_pc": "Investment per person (log)",
    "canon": "Canon per person (log)",
    "canon_change": "Change in canon (log)",
    "canon_share": "Share of investment paid with canon",
    "population": "Population (log)",
}
d["spent"] = (d.inv_nov / d.budget.where(d.budget > 0)).clip(0, 1.2)
d["vs_past"] = np.log((d.inv_nov + 1e4) / (past + 1e4))
d["inv_pc"] = np.log((d.inv_nov / d["pop"]).clip(lower=1))
d["canon"] = np.log1p(canon_pc.clip(lower=0))
d["canon_change"] = d.canon - np.log1p(canon_before.clip(lower=0))
d["canon_share"] = (d.inv_canon / d.inv_nov.where(d.inv_nov > 0)).clip(0, 1)
d["population"] = np.log(d["pop"])

# target: 1 if the district invests more the next year
d["next_inv"] = by.inv.shift(-1)
d["more"] = (d.next_inv > d.inv).astype(int)
d = d[(d.canon_pc >= MIN_CANON) & (d.inv > 0)].dropna(subset=list(FEATURES))

known = d[d.next_inv.notna()]
train, test = known[known.ano.isin(TRAIN)], known[known.ano == TEST]
print(f"Train: {len(train)} district-years ({train.more.mean():.0%} invested more). "
      f"Test: {len(test)} districts ({test.more.mean():.0%}).")

# %% 2. Matrices: X standardised, y as a vector of 0 and 1
X_train, y_train = train[list(FEATURES)].to_numpy(), train.more.to_numpy()
X_test, y_test = test[list(FEATURES)].to_numpy(), test.more.to_numpy()


def models():
    """StandardScaler learns the mean and deviation from the training data only."""
    return {
        "Logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
        "Random forest": make_pipeline(StandardScaler(), RandomForestClassifier(
            n_estimators=500, min_samples_leaf=20, random_state=SEED, n_jobs=-1)),
    }


# %% 3. Train on 2014-2015 and 2018-2019, test on 2022-2023
fitted = {name: m.fit(X_train, y_train) for name, m in models().items()}
score = {name: m.predict_proba(X_test)[:, 1] for name, m in fitted.items()}
score["Unspent budget only"] = 1 - test.spent.to_numpy()   # the one-number rule


def ranking(s):
    """Chance that a district that did invest more was ranked above one that did not (AUC)."""
    return round(float(roc_auc_score(y_test, s)), 3)


accuracy = {n: round(float(accuracy_score(y_test, score[n] > 0.5)), 3) for n in fitted}
print("Ranking quality (0.5 = chance, 1 = perfect):", {n: ranking(s) for n, s in score.items()})
print("Accuracy:", accuracy, "| always saying 'no':", round(1 - y_test.mean(), 3))

# %% 4. Chart data: five groups, from the lowest to the highest predicted chance
LABELS = ["Lowest", "2", "3", "4", "Highest"]
rows = []
for name, s in score.items():
    group = pd.qcut(pd.Series(s).rank(method="first"), 5, labels=LABELS)
    for label in LABELS:
        hit = y_test[(group == label).to_numpy()]
        rows.append({"model": name, "group": label, "invested_more": round(hit.mean() * 100, 1), "districts": len(hit)})
groups = pd.DataFrame(rows)
print(groups.pivot(index="group", columns="model", values="invested_more").loc[LABELS])

# %% 5. What the models use
coef = dict(zip(FEATURES, fitted["Logistic regression"][-1].coef_[0].round(2).tolist()))
perm = permutation_importance(fitted["Random forest"], X_test, y_test, scoring="roc_auc", n_repeats=20, random_state=SEED)
importance = dict(zip(FEATURES, perm.importances_mean.round(3).tolist()))
use = pd.DataFrame({"input": FEATURES, "logit_coefficient": coef, "forest_importance": importance})
print(use.sort_values("forest_importance", ascending=False).to_string(index=False))


def share_by_fifth(values):
    """% of test districts that invested more, from the lowest fifth to the highest."""
    fifth = pd.qcut(values.rank(method="first"), 5, labels=LABELS)
    return (test.more.groupby(fifth, observed=False).mean() * 100).round(1).to_dict()


# The hypothesis is about canon: compare the districts by canon per person and by budget spent
top = test.canon_pc.rank(method="first") > len(test) * 0.8
simple = {
    "by_canon_per_person": share_by_fifth(test.canon_pc),
    "by_budget_spent": share_by_fifth(test.spent),
    "highest_canon_fifth_vs_rest": [round(float(test.more[top].mean() * 100), 1), round(float(test.more[~top].mean() * 100), 1)],
}
print(json.dumps(simple, indent=1))

# %% 6. Checks: other training years, a 5% threshold and all districts
def check(tr, te):
    return {n: round(float(roc_auc_score(te.more, m.fit(tr[list(FEATURES)].to_numpy(), tr.more).predict_proba(
        te[list(FEATURES)].to_numpy())[:, 1])), 3) for n, m in models().items()}


more5 = known.assign(more=(known.next_inv > known.inv * 1.05).astype(int))
checks = {
    "train 2014, test 2018": check(known[known.ano == 2014], known[known.ano == 2018]),
    "train 2018, test 2022": check(known[known.ano == 2018], test),
    "train every year 2014-2021, test 2022": check(known[known.ano.between(2014, 2021)], test),
    "target: at least 5% more": check(more5[more5.ano.isin(TRAIN)], more5[more5.ano == TEST]),
}
print(json.dumps(checks, indent=1))

# %% 7. Forecast for 2027: train on the three changes of mayor, apply to 2026
changes = known[known.ano.isin(TRAIN + [TEST])]
now = d[d.ano == NOW].copy()
for name, m in models().items():
    now[name] = m.fit(changes[list(FEATURES)].to_numpy(), changes.more).predict_proba(now[list(FEATURES)].to_numpy())[:, 1]
now["probability"] = now[["Logistic regression", "Random forest"]].mean(axis=1)

topo = pd.read_json(source("data/geo/peru_districts_departments.topojson"), typ="series")
names = pd.DataFrame([g["properties"] for g in topo["objects"]["districts"]["geometries"]])
names = names.set_index(names.code.astype(str).str.zfill(6))[["district", "department"]]
forecast = now.set_index("ub").join(names)
forecast = pd.DataFrame({
    "district": forecast.district, "department": forecast.department,
    "probability_2027": (forecast.probability * 100).round(0),
    "budget_spent_nov_2026": (forecast.spent * 100).round(0),
    "canon_pc_2026": forecast.canon_pc.round(0),
}).rename_axis("code").sort_values(["probability_2027", "code"], ascending=[False, True])  # code breaks ties
print(f"2027: {len(forecast)} districts, average chance {now.probability.mean():.0%}, "
      f"above 50% in {(now.probability > .5).mean():.0%}")
print(forecast.head(5).to_string())

# %% 8. Save
OUT.mkdir(parents=True, exist_ok=True)
groups.to_csv(OUT / "ml_groups.csv", index=False)
forecast.rename_axis("code").to_csv(OUT / "ml_forecast_2027.csv")
summary = {
    "seed": SEED, "min_canon_pc": MIN_CANON, "train_years": TRAIN, "test_year": TEST,
    "train_n": len(train), "test_n": len(test), "test_invested_more": round(float(y_test.mean()), 3),
    "ranking_auc": {n: ranking(s) for n, s in score.items()}, "ranking_auc_canon_only": ranking(test.canon.to_numpy()),
    "accuracy": accuracy, "accuracy_always_no": round(float(1 - y_test.mean()), 3),
    "logit_coefficients": coef, "forest_importance": importance, "invested_more_2023": simple, "checks_auc": checks,
    "forecast_2027": {"districts": len(forecast), "mean": round(float(now.probability.mean()), 3),
                      "above_50": int((now.probability > .5).sum())},
}
(OUT / "ml_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print("Saved in", OUT)
