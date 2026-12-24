# Fiche 7 : quand les choses tournent mal

Mesuré en validation sur FD001. Erreur typique (RMSE) en vols ; normal : 13,2.

| Situation | Erreur |
|---|---|
| Bruit ajouté sur tous les capteurs | 15,6 |
| Un capteur bloqué sur sa valeur de moteur neuf (moyenne) | 14,7 |
| Panne reconnue, capteur neutralisé | 14,4 |
| Panne reconnue, modèle entraîné à ces pannes | 13,8 |
| Nouveau type de panne (moteurs FD003) | 19,9 |
| Nouvelles conditions de vol (moteurs FD002) | 38,4 |

**Lecture.** Le modèle supporte la perte d'un capteur parce que plusieurs disent la même chose. Un capteur bloqué le rend trop optimiste (le moteur « paraît » neuf) : c'est le sens dangereux. S'entraîner avec des capteurs manquants rattrape une bonne partie de la perte. Hors de ses conditions d'apprentissage, il ne vaut plus rien : il faut le réentraîner.

**Limite.** La détection de la panne du capteur est supposée faite, elle n'est pas programmée.

## Questions d'entretien
- *Que ferais-tu en production ?* Surveiller les entrées (capteur immobile, conditions inconnues) et refuser de répondre plutôt que répondre faux.
