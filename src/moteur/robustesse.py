"""Piste 3 : que devient le modèle quand les choses tournent mal ?

Tout est mesuré en validation (moteurs d'entraînement jamais appris), sur FD001.
"""
import numpy as np
import pandas as pd

from . import donnees, evaluation, variables
from .modeles import MODELES, regimes


def figer(df: pd.DataFrame, capteur: str) -> pd.DataFrame:
    """Capteur bloqué : il répète pour toujours sa première mesure (celle du moteur neuf)."""
    sortie = df.copy()
    sortie[capteur] = df.groupby("moteur")[capteur].transform("first")
    return sortie


def neutraliser(z: pd.DataFrame, capteur: str) -> pd.DataFrame:
    """Capteur reconnu en panne : remplacé par la valeur moyenne de la flotte."""
    return z.assign(**{capteur: 0.0})


def apprendre(train: pd.DataFrame, masque: bool, graine: int = 0):
    """Boosting ; avec `masque`, appris aussi sur des copies où un capteur manque."""
    norm = variables.Normaliseur(regimes("FD001")).fit(train)
    z = norm.transform(train)
    x, y = [variables.resumer(z)], [variables.vols_restants(train)]
    if masque:
        rng = np.random.default_rng(graine)
        cache = z.copy()
        for moteur in cache.moteur.unique():
            cache.loc[cache.moteur == moteur, rng.choice(norm.capteurs)] = 0.0
        x.append(variables.resumer(cache))
        y.append(y[0])
    modele = MODELES["boosting"]().fit(pd.concat(x), pd.concat(y))
    return norm, lambda z: np.clip(modele.predict(variables.resumer(z)), 0, variables.PLAFOND)


def ligne(scenario: str, vrai, pred, capteur: str = "") -> dict:
    ecart = pred - vrai
    return {"scenario": scenario, "capteur": capteur, "rmse": evaluation.rmse(vrai, pred),
            "biais": float(ecart.mean()), "trop_optimiste_20": float(np.mean(ecart > 20))}


def main() -> None:
    train, _, _ = donnees.charger("FD001")
    coupes = evaluation.points_de_coupe(train)
    vrai = variables.vols_restants(train).to_numpy()
    sorties: dict[tuple, np.ndarray] = {}

    def noter(cle, val, valeurs):
        sorties.setdefault(cle, np.zeros(len(train)))[val] = valeurs

    for appr, val in evaluation.plis(train["moteur"]):
        norm, simple = apprendre(train.iloc[appr], masque=False)
        _, robuste = apprendre(train.iloc[appr], masque=True)
        parc = train.iloc[val]
        z = norm.transform(parc)
        noter(("normal", ""), val, simple(z))
        noter(("normal, modèle entraîné aux pannes", ""), val, robuste(z))
        rng = np.random.default_rng(int(val[0]))
        bruit = z.copy()
        bruit[norm.capteurs] += rng.normal(0, 0.5, (len(z), len(norm.capteurs)))
        noter(("bruit ajouté (0,5 écart-type)", ""), val, simple(bruit))
        for c in norm.capteurs:
            bloque = norm.transform(figer(parc, c))
            noter(("capteur bloqué", c), val, simple(bloque))
            noter(("capteur décalé d'un écart-type", c), val, simple(z.assign(**{c: z[c] + 1})))
            noter(("panne détectée, capteur neutralisé", c), val, simple(neutraliser(z, c)))
            noter(("panne détectée, modèle entraîné aux pannes", c), val, robuste(neutraliser(z, c)))

    lignes = [ligne(s, vrai[coupes], p[coupes], c) for (s, c), p in sorties.items()]

    norm, modele = apprendre(train, masque=False)
    for jeu, nom in (("FD003", "nouveau type de panne (FD003)"), ("FD002", "nouvelles conditions de vol (FD002)")):
        autre, _, _ = donnees.charger(jeu)
        ou = evaluation.points_de_coupe(autre)
        y = variables.vols_restants(autre).to_numpy()
        lignes.append(ligne(nom, y[ou], modele(norm.transform(autre))[ou]))

    detail = pd.DataFrame(lignes)
    detail.to_csv(donnees.RESULTATS / "robustesse_detail.csv", index=False, float_format="%.3f")
    ordre = detail.scenario.unique()
    resume = detail.groupby("scenario").agg(rmse_moyen=("rmse", "mean"), rmse_pire=("rmse", "max"),
                                            trop_optimiste_20=("trop_optimiste_20", "mean")).loc[ordre]
    resume.to_csv(donnees.RESULTATS / "robustesse.csv", float_format="%.3f")
    print(resume.round(3).to_string())
    pires = detail[detail.scenario == "capteur bloqué"].nlargest(3, "rmse")
    print(pires[["capteur", "rmse", "biais"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()
