"""Étape 9 : données de la vue 3D.

Chaque moteur montré est prédit par un modèle qui ne l'a jamais vu (validation).
"""
import json

import numpy as np

from . import donnees, evaluation, modeles, variables

# Table 2 de Saxena et al. (2008) : (capteur, symbole, libellé, module du réacteur)
INFOS = [
    ("s2", "T24", "Température, sortie compresseur BP", "bp"),
    ("s3", "T30", "Température, sortie compresseur HP", "hp"),
    ("s4", "T50", "Température, sortie turbine BP", "tbp"),
    ("s7", "P30", "Pression totale, sortie compresseur HP", "hp"),
    ("s8", "Nf", "Vitesse de la soufflante", "fan"),
    ("s9", "Nc", "Vitesse du corps haute pression", "hp"),
    ("s11", "Ps30", "Pression statique, sortie compresseur HP", "hp"),
    ("s12", "phi", "Débit carburant / Ps30", "cc"),
    ("s13", "NRf", "Vitesse corrigée de la soufflante", "fan"),
    ("s14", "NRc", "Vitesse corrigée du corps HP", "hp"),
    ("s15", "BPR", "Taux de dilution", "flux"),
    ("s17", "htBleed", "Enthalpie de l'air prélevé", "hp"),
    ("s20", "W31", "Air de refroidissement, turbine HP", "thp"),
    ("s21", "W32", "Air de refroidissement, turbine BP", "tbp"),
]


def main() -> None:
    train, _, _ = donnees.charger("FD001")
    pred = modeles.validation("boosting", train, "FD001")
    norm = variables.Normaliseur(1).fit(train)  # seulement pour l'affichage des capteurs
    z = norm.transform(train)
    duree = train.groupby("moteur").vol.max().sort_values()
    vrai = variables.vols_restants(train)
    erreur = (train.assign(e=np.abs(pred - vrai)).groupby("moteur").e.mean())
    choix = {int(duree.index[0]): "vie courte", int(duree.index[len(duree) // 2]): "vie médiane",
             int(duree.index[-1]): "vie longue"}
    choix.setdefault(int(erreur.idxmax()), "le pire cas du modèle")
    moteurs = []
    for m, nom in choix.items():
        masque = (train.moteur == m).to_numpy()
        lisse = z.loc[masque, [i[0] for i in INFOS]].rolling(10, min_periods=1).mean()
        moteurs.append({"id": m, "nom": nom, "pred": [round(float(p), 1) for p in pred[masque]],
                        "capteurs": {c: [round(float(v), 2) for v in lisse[c]] for c in lisse}})
    sortie = {"plafond": variables.PLAFOND, "fenetre": evaluation.FENETRE_MIN,
              "infos": [dict(zip(("id", "symbole", "libelle", "module"), i)) for i in INFOS],
              "moteurs": moteurs}
    chemin = donnees.RACINE / "web" / "donnees.js"
    chemin.write_text("window.DONNEES=" + json.dumps(sortie, ensure_ascii=False) + ";\n", encoding="utf-8")
    print([(m["id"], m["nom"], len(m["pred"])) for m in moteurs], chemin.stat().st_size)


if __name__ == "__main__":
    main()
