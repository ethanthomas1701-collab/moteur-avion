"""Mesures d'erreur et découpage par moteur."""
import numpy as np
import pandas as pd


def rmse(vrai, pred) -> float:
    return float(np.sqrt(np.mean((np.asarray(pred, float) - np.asarray(vrai, float)) ** 2)))


def score_nasa(vrai, pred) -> float:
    """Somme des pénalités : annoncer la panne trop tard coûte plus cher que trop tôt."""
    d = np.asarray(pred, float) - np.asarray(vrai, float)
    return float(np.sum(np.where(d < 0, np.exp(-d / 13), np.exp(d / 10)) - 1))


def plis(moteurs: pd.Series, k: int = 5, graine: int = 0):
    """Découpe par moteur entier : un moteur n'est jamais à la fois appris et évalué."""
    ids = np.random.default_rng(graine).permutation(moteurs.unique())
    for partie in np.array_split(ids, k):
        val = moteurs.isin(partie).to_numpy()
        yield np.flatnonzero(~val), np.flatnonzero(val)


def points_de_coupe(train: pd.DataFrame, par_moteur: int = 5, graine: int = 1) -> np.ndarray:
    """Positions de vols tirés au hasard, pour imiter un test coupé avant la panne."""
    rng = np.random.default_rng(graine)
    positions = pd.Series(np.arange(len(train)), index=train.index)
    choisis = []
    for _, p in positions.groupby(train["moteur"]):
        candidats = p.to_numpy()[FENETRE_MIN:]
        choisis.extend(rng.choice(candidats, size=min(par_moteur, len(candidats)), replace=False))
    return np.sort(np.array(choisis))


FENETRE_MIN = 30
