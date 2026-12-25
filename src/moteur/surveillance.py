"""Savoir quand ne pas croire l'estimation.

Deux alarmes, apprises sur les moteurs d'entraînement seuls :
- capteur bloqué : la même valeur plus longtemps que tout ce qui a été vu à l'entraînement ;
- conditions inconnues : des réglages de vol hors de ceux appris.
Règle fixée avant la mesure.
    python -m moteur.surveillance
"""
import numpy as np
import pandas as pd

from . import donnees, evaluation, variables
from .modeles import regimes

MARGE = 0.1  # part de l'étendue d'un réglage tolérée au-delà de ce qui a été vu


def repetitions(df: pd.DataFrame, capteur: str) -> pd.Series:
    """À chaque vol : depuis combien de vols d'affilée le capteur donne cette valeur."""
    nouveau = df[capteur].ne(df[capteur].shift()) | df["moteur"].ne(df["moteur"].shift())
    return df.groupby(nouveau.cumsum()).cumcount() + 1


class Surveillant:
    def __init__(self, nb_regimes: int):
        self.nb_regimes = nb_regimes

    def fit(self, train: pd.DataFrame) -> "Surveillant":
        norm = variables.Normaliseur(self.nb_regimes).fit(train)
        self.maximum = {c: int(repetitions(train, c).max()) for c in norm.capteurs}
        reglages = train[donnees.REGLAGES]
        groupes = reglages.groupby(norm.kmeans.labels_)
        bas, haut = groupes.min(), groupes.max()
        jeu = (MARGE * (haut - bas)).clip(lower=0.01)
        self.bas, self.haut = (bas - jeu).to_numpy(), (haut + jeu).to_numpy()
        return self

    def bloques(self, df: pd.DataFrame) -> pd.DataFrame:
        return pd.DataFrame({c: repetitions(df, c) > n for c, n in self.maximum.items()}, index=df.index)

    def inconnues(self, df: pd.DataFrame) -> pd.Series:
        x = df[donnees.REGLAGES].to_numpy()[:, None, :]
        connu = ((x >= self.bas) & (x <= self.haut)).all(axis=2).any(axis=1)
        return pd.Series(~connu, index=df.index)


def panne(df: pd.DataFrame, capteur: str, debut: int) -> pd.DataFrame:
    """Le capteur d'un moteur se fige au vol `debut` sur la valeur qu'il donnait alors."""
    sortie = df.copy()
    sortie.loc[sortie["vol"] >= debut, capteur] = df.loc[df["vol"] == debut, capteur].iloc[0]
    return sortie


def main() -> None:
    train, _, _ = donnees.charger("FD001")
    rng = np.random.default_rng(0)
    fausses, essais = {}, []
    for appr, val in evaluation.plis(train["moteur"]):
        garde = Surveillant(regimes("FD001")).fit(train.iloc[appr])
        for moteur, m in train.iloc[val].groupby("moteur"):
            fausses[moteur] = bool(garde.bloques(m).any(axis=None) or garde.inconnues(m).any())
            debut = int(rng.integers(evaluation.FENETRE_MIN, len(m) - evaluation.FENETRE_MIN))
            for c in garde.maximum:
                alarme = garde.bloques(panne(m, c, debut))[c].to_numpy()[debut - 1:]
                essais.append({"capteur": c, "vu": bool(alarme.any()),
                               "delai": int(alarme.argmax()) if alarme.any() else np.nan})
    essais = pd.DataFrame(essais)
    par_capteur = essais.groupby("capteur").agg(detecte=("vu", "mean"), delai_median=("delai", "median"))
    par_capteur.to_csv(donnees.RESULTATS / "surveillance.csv", float_format="%.3f")
    print(par_capteur.round(2).to_string())
    print(f"pannes détectées : {essais.vu.mean():.1%} ; délai médian : {essais.delai.median():.0f} vols")
    print(f"moteurs sains avec une fausse alarme : {sum(fausses.values())} sur {len(fausses)}")
    garde = Surveillant(regimes("FD001")).fit(train)
    for jeu in ("FD002", "FD003"):
        autre, _, _ = donnees.charger(jeu)
        print(f"{jeu} : {garde.inconnues(autre).mean():.1%} des vols en conditions inconnues")


if __name__ == "__main__":
    main()
