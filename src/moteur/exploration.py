"""Étape 3 : quels capteurs signalent l'usure ? (entraînement seulement)"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from . import donnees, variables


def main() -> None:
    figures = donnees.RESULTATS / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    lignes = []
    for jeu in donnees.JEUX:
        train, _, _ = donnees.charger(jeu)
        norm = variables.Normaliseur(6 if jeu in ("FD002", "FD004") else 1).fit(train)
        z = norm.transform(train)
        rul = variables.vols_restants(train, None)
        for c in norm.capteurs:
            lignes.append({"jeu": jeu, "capteur": c, "correlation_rang": z[c].corr(rul, method="spearman")})
    tableau = pd.DataFrame(lignes)
    tableau.to_csv(donnees.RESULTATS / "capteurs.csv", index=False, float_format="%.3f")

    train, _, _ = donnees.charger("FD001")
    norm = variables.Normaliseur(1).fit(train)
    z = norm.transform(train)
    rul = variables.vols_restants(train, None)
    forts = (tableau[tableau.jeu == "FD001"].set_index("capteur").correlation_rang.abs()
             .sort_values(ascending=False).head(6).index)
    fig, axes = plt.subplots(3, 2, figsize=(10, 9), sharex=True)
    for ax, c in zip(axes.flat, forts):
        for m in (1, 2, 3, 4, 5):
            ax.plot(-rul[train.moteur == m], z.loc[train.moteur == m, c].rolling(10).mean(), lw=0.8)
        ax.set_title(f"Capteur {c}")
    for ax in axes[-1]:
        ax.set_xlabel("Vols avant la panne (0 = panne)")
    fig.suptitle("FD001 : les capteurs qui dérivent avant la panne (5 moteurs)")
    fig.tight_layout()
    fig.savefig(figures / "capteurs_FD001.png", dpi=130)

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(train.groupby("moteur").vol.max(), bins=20)
    ax.set(title="FD001 : durée de vie des 100 moteurs", xlabel="Vols avant la panne", ylabel="Moteurs")
    fig.tight_layout()
    fig.savefig(figures / "durees_FD001.png", dpi=130)
    print(tableau[tableau.jeu == "FD001"].sort_values("correlation_rang").to_string(index=False))


if __name__ == "__main__":
    main()
