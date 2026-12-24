"""Étape 9 : données de la vue 3D, dans des unités lisibles.

Chaque moteur montré est prédit par un modèle qui ne l'a jamais vu (validation).
"""
import json

import numpy as np

from . import donnees, evaluation, explication, incertitude, modeles, variables

# Table 2 de Saxena et al. (2008) : (capteur, symbole, nom courant, ce qu'il mesure,
# station du réacteur, unité, conversion depuis l'unité impériale)
CELSIUS = lambda rankine: (rankine - 491.67) * 5 / 9
BAR = lambda psia: psia * 0.0689476
KG = lambda lbm: lbm * 0.453592
TEL = lambda x: x
INFOS = [
    ("s8", "Nf", "Régime de la soufflante", "Vitesse de rotation de la grande hélice à l'entrée.", "fan", "tr/min", TEL),
    ("s13", "NRf", "Régime soufflante corrigé", "La même vitesse, ramenée à des conditions d'air standard.", "fan", "tr/min", TEL),
    ("s15", "BPR", "Taux de dilution", "Air qui contourne le cœur divisé par l'air qui le traverse.", "flux", "", TEL),
    ("s2", "T24", "Chaleur après le 1er compresseur", "Température de l'air à la sortie du compresseur basse pression.", "bp", "°C", CELSIUS),
    ("s9", "Nc", "Régime du cœur", "Vitesse de rotation de l'arbre haute pression.", "hp", "tr/min", TEL),
    ("s14", "NRc", "Régime du cœur corrigé", "La même vitesse, ramenée à des conditions d'air standard.", "hp", "tr/min", TEL),
    ("s17", "htBleed", "Énergie de l'air prélevé", "Énergie de l'air prélevé sur le compresseur pour d'autres usages.", "hp", "", TEL),
    ("s3", "T30", "Chaleur en sortie de compression", "Température de l'air juste avant la chambre de combustion.", "hp", "°C", CELSIUS),
    ("s7", "P30", "Pression en sortie de compression", "Pression totale de l'air juste avant la chambre de combustion.", "hp", "bar", BAR),
    ("s11", "Ps30", "Pression statique avant combustion", "Pression des parois au même endroit, sans l'effet de la vitesse de l'air.", "hp", "bar", BAR),
    ("s12", "phi", "Carburant rapporté à la pression", "Débit de carburant divisé par la pression avant combustion.", "cc", "", TEL),
    ("s20", "W31", "Air de refroidissement, turbine HP", "Air frais envoyé protéger la première turbine de la chaleur.", "thp", "kg/s", KG),
    ("s21", "W32", "Air de refroidissement, turbine BP", "Air frais envoyé protéger la seconde turbine.", "tbp", "kg/s", KG),
    ("s4", "T50", "Chaleur en sortie de turbine", "Température des gaz après la dernière turbine.", "tbp", "°C", CELSIUS),
]


def main() -> None:
    train, _, _ = donnees.charger("FD001")
    pred = modeles.validation("boosting", train, "FD001")
    bas, haut, _ = incertitude.validation_calibree(train, "FD001")
    contrib, bases = explication.contributions(train, "FD001")
    duree = train.groupby("moteur").vol.max().sort_values()
    erreur = (train.assign(e=np.abs(pred - variables.vols_restants(train)))
              .groupby("moteur").e.mean().sort_values())
    choix = {}
    for moteur, nom in [(duree.index[0], "vie très courte"), (duree.index[25], "vie courte"),
                        (duree.index[50], "vie médiane"), (duree.index[75], "vie longue"),
                        (duree.index[-1], "vie très longue"), (erreur.index[-1], "le pire cas du modèle"),
                        (erreur.index[0], "le mieux estimé")]:
        choix.setdefault(int(moteur), nom)

    sain = train.vol <= evaluation.FENETRE_MIN
    infos = []
    for c, symbole, nom, quoi, station, unite, conv in INFOS:
        valeurs = conv(train[c].astype(float))
        # Bruit normal d'un capteur : dispersion typique pendant les vols sains d'un moteur.
        bruit = float(valeurs[sain].groupby(train.moteur[sain]).std().mean())
        ecarts = valeurs.groupby(train.moteur).apply(lambda v: v.tail(10).mean() - v.head(30).mean())
        monte = float((ecarts > 0).mean())
        tendance = "monte" if monte >= .9 else "descend" if monte <= .1 else "varie"
        infos.append({"id": c, "symbole": symbole, "nom": nom, "quoi": quoi, "station": station,
                      "unite": unite, "bruit": bruit, "tendance": tendance})
    moteurs = []
    for m, nom in choix.items():
        masque = (train.moteur == m).to_numpy()
        valeurs = {c: conv(train.loc[masque, c].astype(float)).rolling(10, min_periods=1).mean()
                   for c, *_, conv in INFOS}
        moteurs.append({"id": m, "nom": nom, "pred": [round(float(p), 1) for p in pred[masque]],
                        "bas": [round(float(p), 1) for p in bas[masque]],
                        "haut": [round(float(p), 1) for p in haut[masque]],
                        "base": round(float(bases[masque][0]), 1),
                        "poids": {c: [round(float(x), 1) for x in contrib.loc[masque, c]] for c in contrib},
                        "capteurs": {c: [round(float(x), 4) for x in v] for c, v in valeurs.items()}})
    sortie = {"plafond": variables.PLAFOND, "fenetre": evaluation.FENETRE_MIN,
              "infos": infos, "moteurs": moteurs}
    chemin = donnees.RACINE / "web" / "donnees.js"
    chemin.write_text("window.DONNEES=" + json.dumps(sortie, ensure_ascii=False) + ";\n", encoding="utf-8")
    print([(m["id"], len(m["pred"])) for m in moteurs], chemin.stat().st_size)
    print({i["symbole"]: i["tendance"] for i in infos})


if __name__ == "__main__":
    main()
