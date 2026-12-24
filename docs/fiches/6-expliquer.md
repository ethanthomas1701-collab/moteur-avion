# Fiche 6 : expliquer une prédiction

**SHAP.** Pour chaque vol, l'estimation est découpée : valeur moyenne (87 vols) + la part de chaque variable. La somme redonne exactement la prédiction (vérifié dans le code). L'idée vient du partage des gains en théorie des jeux (valeurs de Shapley).

**Ce qu'on voit sur FD001.** En moyenne, l'âge du moteur pèse le plus (8,8 vols), puis T30 (6,6), le taux de dilution (4,4), T50 (4,0) et Ps30 (4,0).

**Pièges.**
- SHAP explique le **modèle**, pas la physique. Il ne dit pas quelle pièce est usée.
- Quand deux capteurs disent la même chose, ils se partagent le crédit : une petite part ne veut pas dire « inutile ».
- Le poids de l'âge est à surveiller : un modèle peut trop compter sur « les moteurs tombent vers 200 vols ».

## Questions d'entretien
- *Pourquoi expliquer ?* Un mécanicien n'agit pas sur un nombre sorti d'une boîte noire.
- *Une explication prouve-t-elle que le modèle a raison ?* Non, elle montre seulement ce qu'il utilise.
