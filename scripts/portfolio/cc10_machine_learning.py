"""CC10 machine learning: three models on the same municipal data.

1. K-means: groups municipalities by when and how they spend on investment.
2. Isolation forest: flags municipalities whose pattern is far from the rest.
3. Random forest: predicts the share of investment spent in December and
   ranks the variables by permutation importance on held-out data.

Data: MEF open data (monthly execution and canon) and INEI population, the
municipal panel used in the project (data/raw/t1/panel.csv.gz). Years
2019-2025, the period after the 2019 change in canon payment dates.

Output (read by the CC10 charts):
    data/portfolio/cc10/ml_municipalities.csv  one row per municipality
    data/portfolio/cc10/ml_importance.csv      random forest importance
    data/portfolio/cc10/ml_summary.json        k, silhouette, test R2, etc.

Runs locally from the repository root, or in Colab with the notebook
notebooks/portfolio/cc10_machine_learning.ipynb (same code).
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import r2_score, silhouette_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

SEED = 434
YEARS = range(2019, 2026)
RAW = "https://raw.githubusercontent.com/dvegasdelcastillo/dvegasdelcastillo.github.io/main/"
ROOT = Path(__file__).resolve().parents[2] if "__file__" in globals() else Path(".")
OUT = ROOT / "data" / "portfolio" / "cc10"


def source(path):
    """Local file when run inside the repository, GitHub copy otherwise (Colab)."""
    local = ROOT / path
    return local if local.exists() else RAW + path


# --------------------------------------------------------------------------
# 1. Municipal features, 2019-2025
# --------------------------------------------------------------------------
panel = pd.read_csv(source("data/raw/t1/panel.csv.gz"), dtype={"ub": str})
panel = panel[panel.ano.isin(YEARS) & (panel.pob > 0)]

# keep municipalities observed in every month of every year
months = panel.groupby("ub").size()
panel = panel[panel.ub.isin(months[months == 12 * len(YEARS)].index)]

annual = panel.groupby(["ub", "ano"]).agg(cap=("cap", "sum"), cap18=("cap18", "sum"),
                                          canon=("canon", "sum"), pob=("pob", "mean"))
dec = panel[panel.mes == 12].groupby(["ub", "ano"]).cap.sum().rename("cap_dec")
h1 = panel[panel.mes <= 6].groupby(["ub", "ano"]).cap.sum().rename("cap_h1")
annual = annual.join(dec).join(h1)

# totals over the seven years, so that years with little investment weigh less
tot = annual.groupby("ub").sum()
pop = annual.groupby("ub").pob.mean()
feat = pd.DataFrame({
    "dec_share": tot.cap_dec / tot.cap * 100,          # % of investment spent in December
    "h1_share": tot.cap_h1 / tot.cap * 100,            # % spent January to June
    "canon_dep": tot.cap18 / tot.cap * 100,            # % of investment paid with canon
    "canon_pc": tot.canon / len(YEARS) / pop,          # canon per person per year (soles)
    "cap_pc": tot.cap / len(YEARS) / pop,              # investment per person per year (soles)
    "pop": pop,
})
# drop municipalities with no or negative net investment (reversals make shares meaningless)
feat = feat[(tot.cap > 0) & feat.dec_share.between(0, 100) & feat.h1_share.between(0, 100)
            & feat.canon_dep.between(0, 100)].dropna()
feat["log_canon_pc"] = np.log1p(feat.canon_pc.clip(lower=0))
feat["log_cap_pc"] = np.log(feat.cap_pc)
feat["log_pop"] = np.log(feat["pop"])
print(f"Municipalities: {len(feat)}")

# names and departments from the INEI boundaries used in the map
topo = pd.read_json(source("data/geo/peru_districts_departments.topojson"), typ="series")
names = pd.DataFrame([g["properties"] for g in topo["objects"]["districts"]["geometries"]])
names = names.set_index(names.code.astype(str).str.zfill(6))[["district", "department"]]
feat = feat.join(names)

# INEI district poverty map 2018 (latest at district level). The annex gives only the
# 95% interval of monetary poverty, so the midpoint is used as the estimate. It is
# measured before 2019, so it cannot be a result of how municipalities spend.
# https://www.inei.gob.pe/media/MenuRecursivo/publicaciones_digitales/Est/Lib1718/Anexos.xlsx
pov = pd.read_excel(source("data/raw/inei_pobreza/mapa_pobreza_2018_anexos.xlsx"), "Anexo1",
                    header=None, skiprows=6).iloc[:, [0, 5, 6]]
pov.columns = ["ub", "low", "high"]
pov = pov[pd.to_numeric(pov.ub, errors="coerce").notna()]
pov.index = pov.ub.astype(int).astype(str).str.zfill(6)
feat["poverty"] = ((pov.low.astype(float) + pov.high.astype(float)) / 2).reindex(feat.index)

# --------------------------------------------------------------------------
# 2. K-means on timing and funding (standardised)
# --------------------------------------------------------------------------
CLUSTER_VARS = ["dec_share", "h1_share", "canon_dep", "log_canon_pc", "log_cap_pc"]
Z = StandardScaler().fit_transform(feat[CLUSTER_VARS])

silhouette = {}
for k in range(2, 7):
    labels = KMeans(n_clusters=k, n_init=20, random_state=SEED).fit_predict(Z)
    silhouette[k] = silhouette_score(Z, labels, random_state=SEED)
k_best = max(silhouette, key=silhouette.get)
km = KMeans(n_clusters=k_best, n_init=20, random_state=SEED).fit(Z)

# number groups from the lowest to the highest December share, so labels are stable
order = feat.groupby(km.labels_).dec_share.mean().sort_values().index
feat["cluster"] = pd.Series(km.labels_, index=feat.index).map({c: i + 1 for i, c in enumerate(order)})
print("Silhouette by k:", {k: round(v, 3) for k, v in silhouette.items()}, "-> k =", k_best)

# --------------------------------------------------------------------------
# 3. Isolation forest on the same variables
# --------------------------------------------------------------------------
iso = IsolationForest(n_estimators=500, contamination=0.03, random_state=SEED).fit(Z)
feat["anomaly_score"] = -iso.score_samples(Z)        # higher = more unusual
feat["anomaly"] = iso.predict(Z) == -1
print(f"Unusual municipalities: {feat.anomaly.sum()}")

# --------------------------------------------------------------------------
# 4. Random forest: what predicts the December share?
# --------------------------------------------------------------------------
RF_VARS = {"log_canon_pc": "Canon per person (log)",
           "canon_dep": "Canon share of investment",
           "log_cap_pc": "Investment per person (log)",
           "log_pop": "Population (log)"}
X, y = feat[list(RF_VARS)], feat.dec_share
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=SEED)
rf = RandomForestRegressor(n_estimators=500, min_samples_leaf=10, random_state=SEED, n_jobs=-1).fit(X_tr, y_tr)
r2_test = r2_score(y_te, rf.predict(X_te))
perm = permutation_importance(rf, X_te, y_te, n_repeats=30, random_state=SEED, n_jobs=-1)
importance = pd.DataFrame({"variable": [RF_VARS[v] for v in RF_VARS],
                           "importance": perm.importances_mean,
                           "low": perm.importances_mean - 1.96 * perm.importances_std,
                           "high": perm.importances_mean + 1.96 * perm.importances_std})
importance = importance.sort_values("importance", ascending=False)
print(f"Random forest test R2: {r2_test:.3f}")
print(importance.round(4).to_string(index=False))

# --------------------------------------------------------------------------
# 5. Robustness: add district poverty (INEI 2018)
# --------------------------------------------------------------------------
rob = feat.dropna(subset=["poverty"])
robust = {"municipalities": int(len(rob)),
          "corr_poverty_dec_share": round(rob.poverty.corr(rob.dec_share), 3),
          "poverty_median_by_cluster": rob.groupby("cluster").poverty.median().round(1).to_dict(),
          "poverty_median_unusual": round(rob[rob.anomaly].poverty.median(), 1),
          "poverty_median_typical": round(rob[~rob.anomaly].poverty.median(), 1)}
for label, cols_rf in (("without_poverty", list(RF_VARS)), ("with_poverty", list(RF_VARS) + ["poverty"])):
    a, b, c_, d = train_test_split(rob[cols_rf], rob.dec_share, test_size=0.25, random_state=SEED)
    m = RandomForestRegressor(n_estimators=500, min_samples_leaf=10, random_state=SEED, n_jobs=-1).fit(a, c_)
    pi = permutation_importance(m, b, d, n_repeats=30, random_state=SEED, n_jobs=-1)
    robust[f"rf_{label}"] = {"test_r2": round(r2_score(d, m.predict(b)), 3),
                             "importance": dict(zip(cols_rf, np.round(pi.importances_mean, 3).tolist()))}
Zp = StandardScaler().fit_transform(rob[CLUSTER_VARS + ["poverty"]])
robust["silhouette_with_poverty"] = {k: round(silhouette_score(
    Zp, KMeans(n_clusters=k, n_init=20, random_state=SEED).fit_predict(Zp), random_state=SEED), 3) for k in range(2, 7)}
print("Robustness with poverty:", json.dumps(robust, indent=1))

# --------------------------------------------------------------------------
# 6. Save
# --------------------------------------------------------------------------
OUT.mkdir(parents=True, exist_ok=True)
cols = ["district", "department", "cluster", "anomaly", "anomaly_score",
        "dec_share", "h1_share", "canon_dep", "canon_pc", "cap_pc", "pop", "poverty"]
(feat[cols].round({"anomaly_score": 3, "dec_share": 1, "h1_share": 1, "canon_dep": 1,
                   "canon_pc": 1, "cap_pc": 1, "pop": 0, "poverty": 1})
     .rename_axis("code").reset_index().to_csv(OUT / "ml_municipalities.csv", index=False))
importance.round(4).to_csv(OUT / "ml_importance.csv", index=False)

profile = feat.groupby("cluster")[CLUSTER_VARS[:3] + ["canon_pc", "cap_pc"]].median().round(1)
profile["n"] = feat.cluster.value_counts().sort_index()
summary = {
    "years": f"{min(YEARS)}-{max(YEARS)}", "municipalities": int(len(feat)), "seed": SEED,
    "k": int(k_best), "silhouette": {int(k): round(v, 3) for k, v in silhouette.items()},
    "cluster_medians": profile.reset_index().to_dict(orient="records"),
    "anomalies": int(feat.anomaly.sum()), "contamination": 0.03,
    "rf_test_r2": round(r2_test, 3), "rf_train_n": int(len(X_tr)), "rf_test_n": int(len(X_te)),
    "robustness_poverty": robust,
}
(OUT / "ml_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(profile.to_string())
