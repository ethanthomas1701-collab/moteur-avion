# Fiche 5 : dire à quel point on est sûr

**Le problème.** « Il reste 59 vols » cache le doute. « Entre 36 et 79 » le montre.

**Régression quantile.** Au lieu de viser la valeur moyenne, un modèle vise la valeur sous laquelle tombent 10 % des cas (bas), un autre 90 % (haut).

**Correction conforme.** Ces quantiles sont souvent trop confiants. On mesure sur des moteurs jamais appris de combien la réalité sort de la fourchette, et on élargit d'autant.

**Résultat** (80 % annoncés) : sur le test, la réalité est dans la fourchette dans 81 % (FD001), 88 % (FD002), 76 % (FD003) et 77 % (FD004) des cas. Largeur moyenne : environ 33 vols.

**Ce que ça ne garantit pas.** « 80 % » vaut en moyenne sur beaucoup de moteurs semblables à ceux appris, pas pour un moteur en particulier.

**Décision.** Alerte quand la borne basse atteint 10 vols : aucune panne sur les 100 moteurs de FD001 et 17 vols gâchés par moteur, contre 27 en décidant sur l'estimation seule (seuil 25). Validation, coûts inventés.

## Questions d'entretien
- *Pourquoi décider sur la borne basse ?* En sécurité, on se prépare au cas défavorable ; et elle se resserre quand le modèle est sûr.
- *Comment sais-tu que les 80 % sont justes ?* Mesurés sur des moteurs jamais appris, puis sur le test.
