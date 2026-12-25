# Combien de vols avant la panne ?

[![Tests](https://github.com/ethanthomas1701-collab/moteur-avion/actions/workflows/tests.yml/badge.svg)](https://github.com/ethanthomas1701-collab/moteur-avion/actions/workflows/tests.yml)

Maintenance prédictive de réacteurs sur les données simulées NASA C-MAPSS : estimer les vols restants avant la panne, en tirer une décision de maintenance, et la montrer sur un réacteur écorché en 3D, avec une visite guidée, une vue de la flotte, la comparaison de deux moteurs et une version anglaise (`web/index.html`, à ouvrir dans un navigateur connecté).

**Démo en ligne : https://moteur-avion.finsight-labs.workers.dev**

[![Le réacteur au fil des vols : les repères passent à l'orange quand les mesures s'éloignent de leur niveau de départ, le cadran descend](docs/demo.gif)](https://moteur-avion.finsight-labs.workers.dev)

## Résultats

Erreur typique (RMSE, en vols) sur les moteurs de test. Cible et vérité plafonnées à 125 ; entre parenthèses, contre la vérité non plafonnée.

| Jeu | Conditions / pannes | Linéaire | Forêt | **Boosting (retenu)** |
|---|---|---|---|---|
| FD001 | 1 / 1 | 18,9 (20,1) | 11,8 (13,2) | **11,8 (13,1)** |
| FD002 | 6 / 1 | 19,8 (31,7) | 13,1 (25,7) | **13,4 (25,8)** |
| FD003 | 1 / 2 | 19,6 (21,0) | 13,0 (14,6) | **11,8 (13,5)** |
| FD004 | 6 / 2 | 23,3 (34,0) | 14,3 (26,5) | **14,2 (26,4)** |

- Le boosting a été choisi en validation (par moteur), avant le test. Forêt et boosting sont très proches.
- L'écart entre les deux chiffres sur FD002 et FD004 vient des moteurs à qui il reste plus de 125 vols : le modèle ne prédit jamais au-delà.
- Un petit réseau convolutif a été essayé : moins bon en validation sur les 4 jeux (`resultats/reseau_validation.csv`), donc non retenu et non mesuré sur le test. Peu de réglages ont été essayés.

**Décision** (FD001, coûts hypothétiques, en validation) : envoyer à l'atelier quand la borne basse atteint 10 vols (voir plus bas). Voir `docs/fiches/4-decider.md`.

## Incertitude, explications, robustesse

- **Fourchette à 80 %** (quantiles + correction conforme) : couverture sur le test de 76 à 88 %, largeur d'environ 33 vols. Alerter sur la borne basse (10 vols) évite toute panne sur les 100 moteurs de FD001 avec 17 vols non utilisés par moteur, contre 27 avec l'estimation seule (validation, coûts hypothétiques).
- **Explications** (SHAP) : la page montre ce que chaque mesure ajoute ou retire à l'estimation.
- **Robustesse** (FD001, validation) : un capteur bloqué fait passer l'erreur de 13,2 à 14,7 vols en moyenne ; sur des conditions de vol jamais apprises elle monte à 38,4. Détail : `docs/fiches/7-robustesse.md`.
- **Surveillance des capteurs** (FD001, moteurs non appris) : les blocages simulés sont tous détectés, délai médian de 3 vols, avec une fausse alarme sur 3 moteurs sains sur 100. Elle signale aussi 85 % des vols de FD002 comme des conditions inconnues. Elle ne voit ni un capteur décalé ou bruité, ni un nouveau type de panne (FD003). La démo permet de simuler un capteur bloqué.

Ces ajouts ont été choisis après une première lecture du test par les modèles de base ; leurs réglages ont été fixés avant d'être mesurés dessus.

## Reproduire

```
python -m venv .venv
.venv\Scripts\pip install -e .[test]
.venv\Scripts\python -m pytest
.venv\Scripts\python -m moteur.exploration
.venv\Scripts\python -m moteur.modeles --test
.venv\Scripts\python -m moteur.incertitude --test
.venv\Scripts\python -m moteur.decision
.venv\Scripts\python -m moteur.explication
.venv\Scripts\python -m moteur.robustesse
.venv\Scripts\python -m moteur.surveillance
.venv\Scripts\python -m moteur.export
```

Les données (12 Mo) sont téléchargées et vérifiées automatiquement. Le réseau demande en plus PyTorch : `pip install torch`, puis `python -m moteur.reseau`.

## Limites
Données simulées ; fourchette valable en moyenne, pas moteur par moteur ; seuls les capteurs figés et les conditions inconnues sont détectés ; seuil de décision choisi et évalué sur les mêmes moteurs d'entraînement ; la 3D ne localise pas la panne.

## English summary
Remaining-useful-life prediction for turbofan engines on the simulated NASA C-MAPSS dataset. Gradient boosting on rolling-window features, selected by engine-wise cross-validation, reaches 11.8 to 14.2 cycles test RMSE with RUL capped at 125 (13.1 to 26.4 against uncapped truth). Predictions come with conformalized 80% intervals, SHAP explanations and a sensor-failure study. A small CNN did worse in validation and was dropped. Includes a cost-based maintenance rule and a 3D web demo.

## Source
A. Saxena, K. Goebel, D. Simon, N. Eklund, *Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation*, PHM08, 2008.
