"""Étape 5 bis : petit réseau convolutif sur les 30 derniers vols.

Réglages fixés d'avance, sans regarder le test. Moyenne de 3 graines.
    python -m moteur.reseau [--test]
"""
import argparse

import numpy as np
import pandas as pd
import torch
from torch import nn

from . import donnees, evaluation, variables
from .modeles import mesurer, regimes

APPAREIL = "cuda" if torch.cuda.is_available() else "cpu"
GRAINES = (0, 1, 2)
EPOQUES, LOT = 30, 512


def fenetres(z: pd.DataFrame, longueur: int = variables.FENETRE) -> torch.Tensor:
    """(vols, capteurs, longueur). Au début d'une vie, le premier vol est répété."""
    capteurs = [c for c in z.columns if c not in ("moteur", "vol")]
    sortie = np.empty((len(z), len(capteurs), longueur), dtype=np.float32)
    positions = pd.Series(np.arange(len(z)), index=z.index)
    for _, p in positions.groupby(z["moteur"], sort=False):
        p = p.to_numpy()
        x = z[capteurs].to_numpy(np.float32)[p]
        x = np.vstack([np.repeat(x[:1], longueur - 1, axis=0), x])
        vues = np.lib.stride_tricks.sliding_window_view(x, longueur, axis=0)
        sortie[p] = vues
    return torch.from_numpy(sortie)


def construire(n_capteurs: int) -> nn.Module:
    return nn.Sequential(
        nn.Conv1d(n_capteurs, 32, 5, padding=2), nn.ReLU(),
        nn.Conv1d(32, 32, 5, padding=2), nn.ReLU(),
        nn.Conv1d(32, 16, 3, padding=1), nn.ReLU(),
        nn.Flatten(), nn.Dropout(0.3),
        nn.Linear(16 * variables.FENETRE, 64), nn.ReLU(), nn.Linear(64, 1))


def apprendre(train: pd.DataFrame, jeu: str):
    norm = variables.Normaliseur(regimes(jeu)).fit(train)
    x = fenetres(norm.transform(train)).to(APPAREIL)
    y = torch.tensor(variables.vols_restants(train).to_numpy() / variables.PLAFOND,
                     dtype=torch.float32, device=APPAREIL)
    reseaux = []
    for graine in GRAINES:
        torch.manual_seed(graine)
        net = construire(x.shape[1]).to(APPAREIL)
        optim = torch.optim.Adam(net.parameters(), lr=1e-3, weight_decay=1e-4)
        pas = torch.optim.lr_scheduler.CosineAnnealingLR(optim, EPOQUES)
        for _ in range(EPOQUES):
            for lot in torch.randperm(len(x), device=APPAREIL).split(LOT):
                optim.zero_grad()
                nn.functional.mse_loss(net(x[lot]).squeeze(1), y[lot]).backward()
                optim.step()
            pas.step()
        reseaux.append(net.eval())

    def predire(df: pd.DataFrame) -> np.ndarray:
        entree = fenetres(norm.transform(df)).to(APPAREIL)
        with torch.no_grad():
            sorties = [torch.cat([n(b).squeeze(1) for b in entree.split(4096)]) for n in reseaux]
        moyenne = torch.stack(sorties).mean(0).cpu().numpy() * variables.PLAFOND
        return np.clip(moyenne, 0, variables.PLAFOND)

    return predire


def validation(train: pd.DataFrame, jeu: str) -> np.ndarray:
    pred = np.zeros(len(train))
    for appr, val in evaluation.plis(train["moteur"]):
        pred[val] = apprendre(train.iloc[appr], jeu)(train.iloc[val])
    return pred


def main() -> None:
    args = argparse.ArgumentParser()
    args.add_argument("--test", action="store_true")
    args = args.parse_args()
    lignes = []
    for jeu in donnees.JEUX:
        train, test, rul = donnees.charger(jeu)
        coupes = evaluation.points_de_coupe(train)
        cible = variables.vols_restants(train).to_numpy()
        oof = validation(train, jeu)
        np.save(donnees.RESULTATS / f"oof_reseau_{jeu}.npy", oof)
        ligne = {"jeu": jeu, "modele": "reseau"}
        ligne |= {f"val_{k}": v for k, v in mesurer(cible[coupes], oof[coupes]).items()}
        if args.test:
            derniers = test.groupby("moteur").tail(1).index
            pred = apprendre(train, jeu)(test)[derniers]
            ligne |= {f"test_{k}": v for k, v in
                      mesurer(rul.clip(upper=variables.PLAFOND), pred).items()}
            ligne["test_rmse_sans_plafond"] = evaluation.rmse(rul, pred)
        lignes.append(ligne)
        print({k: round(v, 2) if isinstance(v, float) else v for k, v in ligne.items()}, flush=True)
    pd.DataFrame(lignes).to_csv(donnees.RESULTATS / ("reseau.csv" if args.test else "reseau_validation.csv"),
                                index=False, float_format="%.2f")


if __name__ == "__main__":
    main()
