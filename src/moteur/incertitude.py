"""Piste 1 : une fourchette au lieu d'un seul nombre.

Deux boostings « quantiles » prédisent le bas et le haut, puis une correction conforme
(calibrée sur des moteurs jamais appris) élargit la fourchette jusqu'à la couverture visée.
Réglages fixés avant de regarder le test.
    python -m moteur.incertitude [--test]
"""
import argparse

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor

from . import donnees, evaluation, variables
from .modeles import regimes

COUVERTURE = 0.8


def apprendre(train: pd.DataFrame, jeu: str):
    """Rend une fonction : données brutes -> (bas, haut), avant correction."""
    norm = variables.Normaliseur(regimes(jeu)).fit(train)
    x, y = variables.resumer(norm.transform(train)), variables.vols_restants(train)
    bords = [HistGradientBoostingRegressor(loss="quantile", quantile=q, max_iter=300,
                                           learning_rate=0.03, max_leaf_nodes=15,
                                           min_samples_leaf=50, random_state=0).fit(x, y)
             for q in ((1 - COUVERTURE) / 2, (1 + COUVERTURE) / 2)]

    def predire(df):
        v = variables.resumer(norm.transform(df))
        a, b = (m.predict(v) for m in bords)
        return np.minimum(a, b), np.maximum(a, b)

    return predire


def validation(train: pd.DataFrame, jeu: str, parc: pd.DataFrame | None = None):
    parc = train if parc is None else parc
    bas, haut = np.zeros(len(train)), np.zeros(len(train))
    for appr, val in evaluation.plis(train["moteur"]):
        bas[val], haut[val] = apprendre(train.iloc[appr], jeu)(parc.iloc[val])
    return bas, haut


def correction(bas, haut, vrai, couverture: float = COUVERTURE) -> float:
    """Marge à ajouter de chaque côté (CQR, Romano et al. 2019)."""
    ecart = np.maximum(bas - vrai, vrai - haut)
    rang = min(1.0, np.ceil((len(ecart) + 1) * couverture) / len(ecart))
    return float(np.quantile(ecart, rang, method="higher"))


def borner(bas, haut, marge: float):
    a = np.clip(bas - marge, 0, variables.PLAFOND)
    return a, np.maximum(a, np.clip(haut + marge, 0, variables.PLAFOND))


def mesurer(vrai, bas, haut) -> dict:
    vrai = np.asarray(vrai, float)
    return {"couverture": float(np.mean((vrai >= bas) & (vrai <= haut))),
            "trop_optimiste": float(np.mean(vrai < bas)), "largeur": float(np.mean(haut - bas))}


def validation_calibree(train: pd.DataFrame, jeu: str, parc: pd.DataFrame | None = None):
    """Fourchettes de validation. La marge d'un groupe de moteurs est calibrée sur les autres."""
    bas, haut = validation(train, jeu)
    pb, ph = (bas, haut) if parc is None else validation(train, jeu, parc)
    coupes = evaluation.points_de_coupe(train)
    y = variables.vols_restants(train).to_numpy()
    a, b = pb.copy(), ph.copy()
    for appr, val in evaluation.plis(train["moteur"], graine=3):
        cal = np.intersect1d(appr, coupes)
        a[val], b[val] = borner(pb[val], ph[val], correction(bas[cal], haut[cal], y[cal]))
    return a, b, correction(bas[coupes], haut[coupes], y[coupes])


def main() -> None:
    args = argparse.ArgumentParser()
    args.add_argument("--test", action="store_true")
    args = args.parse_args()
    lignes = []
    for jeu in donnees.JEUX:
        train, test, rul = donnees.charger(jeu)
        coupes = evaluation.points_de_coupe(train)
        y = variables.vols_restants(train).to_numpy()
        a, b, marge = validation_calibree(train, jeu)
        ligne = {"jeu": jeu, "marge": marge}
        ligne |= {f"val_{k}": v for k, v in mesurer(y[coupes], a[coupes], b[coupes]).items()}
        if args.test:
            derniers = test.groupby("moteur").tail(1).index
            bt, ht = apprendre(train, jeu)(test)
            ligne |= {f"test_{k}": v for k, v in mesurer(
                rul.clip(upper=variables.PLAFOND), *borner(bt[derniers], ht[derniers], marge)).items()}
        lignes.append(ligne)
        print({k: round(v, 3) if isinstance(v, float) else v for k, v in ligne.items()}, flush=True)
    pd.DataFrame(lignes).to_csv(donnees.RESULTATS / "incertitude.csv", index=False, float_format="%.3f")


if __name__ == "__main__":
    main()
