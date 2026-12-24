"""Étape 8 : à partir de quelle prédiction envoyer le moteur à l'atelier ?

Coûts HYPOTHÉTIQUES, en « nombre d'interventions programmées » :
une panne en vol coûte R ; chaque vol de vie non utilisé coûte 1/200.
Une alerte donnée moins de DELAI vols avant la panne arrive trop tard.
Le seuil est choisi sur les prédictions de validation (moteurs d'entraînement), jamais sur le test.
"""
import pandas as pd

from . import donnees, evaluation, incertitude, modeles

DELAI = 10
SEUILS = range(5, 81, 5)
RAPPORTS = (3, 10, 30)
PERTE_PAR_VOL = 1 / 200


def simuler(train: pd.DataFrame, pred, seuil: float, rapport: float) -> dict:
    d = train[["moteur", "vol"]].assign(pred=pred)
    fin = d.groupby("moteur")["vol"].max()
    alerte = d[(d.vol >= evaluation.FENETRE_MIN) & (d.pred <= seuil)].groupby("moteur")["vol"].min()
    reste = fin - alerte.reindex(fin.index)
    a_temps = reste >= DELAI  # sans alerte : NaN, donc False
    cout = (a_temps * (1 + reste.fillna(0) * PERTE_PAR_VOL) + ~a_temps * rapport).mean()
    return {"seuil": seuil, "rapport": rapport, "cout_moyen": float(cout),
            "pannes": int((~a_temps).sum()), "vols_perdus_moyens": float(reste[a_temps].mean())}


def main() -> None:
    train, _, _ = donnees.charger("FD001")
    regles = {"estimation": modeles.validation("boosting", train, "FD001"),
              "borne basse": incertitude.validation_calibree(train, "FD001")[0]}
    tableau = pd.DataFrame([{"regle": nom} | simuler(train, pred, s, r)
                            for nom, pred in regles.items() for r in RAPPORTS for s in SEUILS])
    tableau.to_csv(donnees.RESULTATS / "decision.csv", index=False, float_format="%.3f")
    print(tableau.loc[tableau.groupby(["rapport", "regle"]).cout_moyen.idxmin()].to_string(index=False))


if __name__ == "__main__":
    main()
