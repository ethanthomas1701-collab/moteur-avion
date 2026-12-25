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

## La surveillance (`surveillance.py`)

Deux alarmes apprises sur les moteurs d'entraînement, règle fixée avant la mesure :
- **capteur bloqué** : la même valeur plus de fois d'affilée que tout ce qui a été vu à l'entraînement ;
- **conditions inconnues** : un réglage de vol hors des plages apprises (marge de 10 %).

Mesuré sur des moteurs non appris (FD001), avec un blocage simulé à un vol tiré au hasard : tous détectés, délai médian 3 vols (11 pour le repère s17, qui donne des valeurs entières et se répète naturellement). Fausse alarme sur 3 moteurs sains sur 100. Conditions inconnues : 85 % des vols de FD002.

**Limites.** Un blocage parfait est le cas le plus facile à voir. Un capteur qui dérive, se décale ou devient bruité n'est pas détecté, ni un nouveau type de panne. L'alarme dit de ne pas croire l'estimation, elle ne la corrige pas.

## Question d'entretien sur la surveillance
- *Pourquoi ne pas utiliser un second modèle ?* Une règle simple se vérifie et s'explique ; elle suffit pour un capteur figé.

## Questions d'entretien
- *Que ferais-tu en production ?* Surveiller les entrées (capteur immobile, conditions inconnues) et refuser de répondre plutôt que répondre faux.
