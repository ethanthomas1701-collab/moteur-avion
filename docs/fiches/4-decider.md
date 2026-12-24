# Fiche 4 : passer d'une prédiction à une décision

Règle : **envoyer le moteur à l'atelier dès que le modèle annonce S vols ou moins.**

- S trop petit : on risque la panne.
- S trop grand : on jette des vols encore utilisables.

Coûts **inventés** (à dire) : intervention = 1, panne = 3, 10 ou 30, vol perdu = 1/200 ; alerte à moins de 10 vols de la panne = trop tard.
Sur FD001, en validation : S = 20 si la panne coûte 3 (1 panne sur 100), S = 25 si elle coûte 10 ou 30 (aucune panne, environ 26 vols perdus par moteur). Détail : resultats/decision.csv.

Encore mieux : décider sur la borne basse de la fourchette (fiche 5).

« Aucune panne » sur 100 moteurs simulés ne veut pas dire « aucun risque », et le seuil est choisi sur ces mêmes 100 moteurs : le résultat est un peu optimiste.

## Questions d'entretien
- *Que changerais-tu avec une vraie compagnie ?* Leurs coûts, leur délai d'organisation d'atelier, et une marge d'incertitude sur la prédiction.
