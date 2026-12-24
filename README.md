# Combien de vols avant la panne ?

Maintenance prédictive de réacteurs sur les données simulées NASA C-MAPSS : estimer les vols restants avant la panne, en tirer une décision de maintenance, et la montrer sur un réacteur écorché en 3D, avec 14 mesures expliquées et la comparaison de deux moteurs (`web/index.html`, à ouvrir dans un navigateur connecté).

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

**Décision** (FD001, coûts hypothétiques, en validation) : envoyer à l'atelier à 25 vols estimés évite toute panne sur 100 moteurs, avec environ 26 vols non utilisés par moteur. Voir `docs/fiches/4-decider.md`.

## Reproduire

```
python -m venv .venv
.venv\Scripts\pip install -e .[test]
.venv\Scripts\python -m pytest
.venv\Scripts\python -m moteur.exploration
.venv\Scripts\python -m moteur.modeles --test
.venv\Scripts\python -m moteur.decision
.venv\Scripts\python -m moteur.export
```

Les données (12 Mo) sont téléchargées et vérifiées automatiquement. Le réseau demande en plus PyTorch : `pip install torch`, puis `python -m moteur.reseau`.

## Limites
Données simulées ; aucune marge d'incertitude sur les prédictions ; seuil de décision choisi et évalué sur les mêmes moteurs d'entraînement ; la 3D ne localise pas la panne.

## English summary
Remaining-useful-life prediction for turbofan engines on the simulated NASA C-MAPSS dataset. Gradient boosting on rolling-window features, selected by engine-wise cross-validation, reaches 11.8 to 14.2 cycles test RMSE with RUL capped at 125 (13.1 to 26.4 against uncapped truth). A small CNN did worse in validation and was dropped. Includes a cost-based maintenance rule and a 3D web demo.

## Source
A. Saxena, K. Goebel, D. Simon, N. Eklund, *Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation*, PHM08, 2008.
