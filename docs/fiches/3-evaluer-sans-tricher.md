# Fiche 3 : évaluer sans tricher

**Fuite de données** : le modèle profite d'une information qu'il n'aura pas en vrai. Ici le piège : mélanger les vols au hasard. Deux vols voisins d'un même moteur se ressemblent tellement que le score serait faussement excellent. On découpe **par moteur entier**.

**Validation croisée** : 5 groupes de moteurs ; on apprend sur 4, on mesure sur le 5e, à tour de rôle.

**Points de coupe** : le test donne des moteurs interrompus à un moment quelconque. En validation on tire donc 5 vols au hasard par moteur.

**Test** : utilisé après tous les choix. S'il servait à choisir, il ne mesurerait plus rien.

**RMSE** : erreur typique en vols, les grosses erreurs pèsent plus.
**Score NASA** : annoncer trop de vols restants (dangereux) coûte plus cher que trop peu. C'est une somme : il dépend du nombre de moteurs, on ne le compare pas d'un jeu à l'autre.

## Questions d'entretien
- *Comment sais-tu qu'il n'y a pas de fuite ?* Découpage par moteur, normalisation apprise sur l'entraînement seul, variables tournées vers le passé, tests automatiques.
- *Pourquoi deux mesures ?* La RMSE ignore le sens de l'erreur, qui compte en sécurité.
