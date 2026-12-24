"""Cible et variables. Tout ce qui s'apprend ici vient des moteurs d'entraînement seuls."""
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

from .donnees import CAPTEURS, REGLAGES

PLAFOND = 125  # au-delà, le moteur est considéré comme sain
FENETRE = 30


def vols_restants(train: pd.DataFrame, plafond: int | None = PLAFOND) -> pd.Series:
    rul = train.groupby("moteur")["vol"].transform("max") - train["vol"]
    return rul.clip(upper=plafond) if plafond else rul


class Normaliseur:
    """Centre et réduit chaque capteur à l'intérieur de son régime de vol."""

    def __init__(self, regimes: int):
        self.regimes = regimes

    def fit(self, train: pd.DataFrame) -> "Normaliseur":
        self.kmeans = KMeans(self.regimes, n_init=10, random_state=0).fit(train[REGLAGES])
        groupes = train[CAPTEURS].groupby(self.kmeans.labels_)
        self.moyenne, self.ecart = groupes.mean(), groupes.std(ddof=0)
        # Un capteur constant dans tous les régimes n'apprend rien.
        constant = train[CAPTEURS].groupby(self.kmeans.labels_).nunique().max() <= 2
        self.capteurs = [c for c in CAPTEURS if not constant[c]]
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        r = self.kmeans.predict(df[REGLAGES])
        valeurs = df[self.capteurs].to_numpy(float)
        moyenne = self.moyenne.loc[r, self.capteurs].to_numpy()
        ecart = self.ecart.loc[r, self.capteurs].to_numpy()
        z = np.divide(valeurs - moyenne, ecart, out=np.zeros_like(valeurs), where=ecart > 1e-8)
        sortie = pd.DataFrame(z, columns=self.capteurs, index=df.index)
        sortie.insert(0, "moteur", df["moteur"])
        sortie.insert(1, "vol", df["vol"])
        return sortie


def resumer(z: pd.DataFrame, fenetre: int = FENETRE) -> pd.DataFrame:
    """Pour chaque vol : valeur, moyenne et pente sur les derniers vols (passé seulement)."""
    capteurs = [c for c in z.columns if c not in ("moteur", "vol")]
    blocs = []
    for _, m in z.groupby("moteur", sort=False):
        x = m["vol"].astype(float)
        glissant = m[capteurs].rolling(fenetre, min_periods=1)
        moyenne = glissant.mean()
        pente = m[capteurs].rolling(fenetre, min_periods=2).cov(x).div(
            x.rolling(fenetre, min_periods=2).var(), axis=0).fillna(0.0)
        blocs.append(pd.concat(
            [m[["vol"]], m[capteurs], moyenne.add_suffix("_moy"), pente.add_suffix("_pente")], axis=1))
    return pd.concat(blocs).loc[z.index]
