# Fiche 1 : le problème et les données

**L'idée.** La maintenance prédictive remplace « on révise tous les N vols » par « on révise quand les mesures montrent de l'usure ».

**Les données.** Des réacteurs simulés par la NASA. Une ligne = un vol : numéro du moteur, numéro du vol, 3 réglages de vol, 21 capteurs.
À l'entraînement, chaque moteur est suivi jusqu'à la panne. Au test, l'historique est coupé avant : il faut deviner ce qu'il reste.

**La cible.** RUL (Remaining Useful Life) = dernier vol du moteur − vol actuel. On la plafonne à 125 : un moteur neuf et un moteur encore à 200 vols de la panne ont les mêmes mesures, demander au modèle de les distinguer lui ferait apprendre du bruit.

**Le bruit et les régimes.** Sur FD002 et FD004, l'avion vole dans 6 conditions différentes. L'altitude change bien plus les capteurs que l'usure : on compare donc chaque mesure à la moyenne de son régime (z = (valeur − moyenne) / écart-type).

**Ce qu'on voit.** Sur FD001, T50 (température après la turbine) et Ps30 (pression après le compresseur) suivent le mieux l'usure. Voir resultats/figures/capteurs_FD001.png.

## Questions d'entretien
- *Pourquoi plafonner la cible ?* Avant l'apparition du défaut, les capteurs ne disent rien du temps restant.
- *Pourquoi normaliser par régime ?* Pour enlever l'effet des conditions de vol et ne garder que celui de l'état du moteur.
- *Limite principale ?* Données simulées : on ne sait pas si cela tiendrait sur de vrais moteurs.
