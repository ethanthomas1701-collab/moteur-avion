# Spécification

Prédire le nombre de vols restants (RUL) d'un réacteur simulé, données NASA C-MAPSS.

- Cible : vols restants, plafonnés à 125 (au-delà le moteur est considéré sain).
- Variables : capteurs non constants, normalisés par régime de vol ; valeur, moyenne et pente sur 30 vols ; numéro du vol.
- Choix des modèles : validation croisée par moteur (5 plis), points de coupe au hasard après le vol 30.
- Test : mesuré seulement pour les modèles retenus, réglages figés avant.
- Mesures : RMSE (en vols) et score NASA (pénalise plus une alerte tardive).
