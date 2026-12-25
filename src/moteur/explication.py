"""Piste 2 : quels capteurs font monter ou baisser une estimation ?

Valeurs SHAP du boosting : pour chaque vol, estimation = valeur moyenne + somme des contributions.
Elles décrivent le raisonnement du modèle, pas la cause physique de l'usure.
"""
import numpy as np
import pandas as pd
import shap

from . import donnees, evaluation, variables
from .modeles import MODELES, regimes


def regrouper(valeurs: np.ndarray, colonnes) -> pd.DataFrame:
    """Additionne valeur, moyenne et pente d'un même capteur ; « vol » reste l'âge."""
    noms = ["age" if c == "vol" else c.split("_")[0] for c in colonnes]
    return pd.DataFrame(valeurs, columns=noms).T.groupby(level=0).sum().T


def contributions(train: pd.DataFrame, jeu: str, parc: pd.DataFrame | None = None):
    """Pour chaque vol, expliqué par un modèle qui n'a jamais vu ce moteur."""
    parc = train if parc is None else parc
    blocs, bases = [], np.zeros(len(train))
    for appr, val in evaluation.plis(train["moteur"]):
        appris = train.iloc[appr]
        norm = variables.Normaliseur(regimes(jeu)).fit(appris)
        modele = MODELES["boosting"]().fit(variables.resumer(norm.transform(appris)),
                                           variables.vols_restants(appris))
        x = variables.resumer(norm.transform(parc.iloc[val]))
        explicateur = shap.TreeExplainer(modele)
        valeurs = explicateur.shap_values(x)
        base = float(np.ravel(explicateur.expected_value)[0])
        if not np.allclose(base + valeurs.sum(axis=1), modele.predict(x), atol=1e-3):
            raise ValueError("Les contributions ne redonnent pas la prédiction")
        bloc = regrouper(valeurs, x.columns)
        bloc.index = val
        blocs.append(bloc)
        bases[val] = base
    return pd.concat(blocs).sort_index(), bases


def main() -> None:
    train, _, _ = donnees.charger("FD001")
    contrib, _ = contributions(train, "FD001")
    importance = contrib.abs().mean().sort_values(ascending=False)
    importance.to_csv(donnees.RESULTATS / "importance.csv", header=["vols"], index_label="capteur",
                      float_format="%.2f")
    print(importance.round(2).to_string())


if __name__ == "__main__":
    main()
