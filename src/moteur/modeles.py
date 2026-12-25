"""Étapes 4 à 7 : modèles classiques, choisis en validation, puis mesurés sur le test.

    python -m moteur.modeles            # validation seule
    python -m moteur.modeles --test     # ajoute la mesure sur le test
"""
import argparse

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge

from . import donnees, evaluation, variables

MODELES = {
    "moyenne": None,
    "lineaire": lambda: Ridge(alpha=1.0),
    "foret": lambda: RandomForestRegressor(200, min_samples_leaf=10, max_features=0.4,
                                           random_state=0, n_jobs=-1),
    "boosting": lambda: HistGradientBoostingRegressor(max_iter=300, learning_rate=0.03,
                                                      max_leaf_nodes=15, min_samples_leaf=50,
                                                      random_state=0),
}


def regimes(jeu: str) -> int:
    return 6 if jeu in ("FD002", "FD004") else 1


def apprendre(nom: str, train: pd.DataFrame, jeu: str):
    """Apprend sur ces moteurs et rend une fonction : données brutes -> vols restants."""
    cible = variables.vols_restants(train)
    if MODELES[nom] is None:
        m = cible.mean()
        return lambda df: np.full(len(df), m)
    norm = variables.Normaliseur(regimes(jeu)).fit(train)
    modele = MODELES[nom]().fit(variables.resumer(norm.transform(train)), cible)
    return lambda df: np.clip(modele.predict(variables.resumer(norm.transform(df))),
                              0, variables.PLAFOND)


def validation(nom: str, train: pd.DataFrame, jeu: str, parc: pd.DataFrame | None = None) -> np.ndarray:
    """Prédiction de chaque vol par un modèle qui n'a jamais vu ce moteur."""
    parc = train if parc is None else parc
    pred = np.zeros(len(train))
    for appr, val in evaluation.plis(train["moteur"]):
        pred[val] = apprendre(nom, train.iloc[appr], jeu)(parc.iloc[val])
    return pred


def mesurer(vrai, pred) -> dict:
    return {"rmse": evaluation.rmse(vrai, pred), "score_nasa": evaluation.score_nasa(vrai, pred),
            "n": len(vrai)}


def main() -> None:
    args = argparse.ArgumentParser()
    args.add_argument("--test", action="store_true")
    args = args.parse_args()
    donnees.RESULTATS.mkdir(exist_ok=True)
    lignes = []
    for jeu in donnees.JEUX:
        train, test, rul = donnees.charger(jeu)
        coupes = evaluation.points_de_coupe(train)
        cible = variables.vols_restants(train).to_numpy()
        derniers = test.groupby("moteur").tail(1).index
        for nom in MODELES:
            oof = validation(nom, train, jeu)
            ligne = {"jeu": jeu, "modele": nom}
            ligne |= {f"val_{k}": v for k, v in mesurer(cible[coupes], oof[coupes]).items()}
            if args.test:
                pred = apprendre(nom, train, jeu)(test)[derniers]
                ligne |= {f"test_{k}": v for k, v in
                          mesurer(rul.clip(upper=variables.PLAFOND), pred).items()}
                ligne["test_rmse_sans_plafond"] = evaluation.rmse(rul, pred)
            lignes.append(ligne)
            print({k: round(v, 2) if isinstance(v, float) else v for k, v in ligne.items()}, flush=True)
    nom_fichier = "modeles.csv" if args.test else "validation.csv"
    pd.DataFrame(lignes).to_csv(donnees.RESULTATS / nom_fichier, index=False, float_format="%.2f")


if __name__ == "__main__":
    main()
