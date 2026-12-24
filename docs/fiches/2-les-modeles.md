# Fiche 2 : les modèles

**Régression** : apprendre une fonction qui, à partir de variables, donne un nombre (ici les vols restants).

**Variables construites.** Un seul vol est très bruité. Pour chaque capteur : sa valeur, sa moyenne sur 30 vols (lisse le bruit) et sa pente (dit si ça se dégrade). Seulement le passé, jamais le futur (un test le vérifie).

- **Référence « moyenne »** : répondre toujours la même chose. Tout modèle doit la battre.
- **Régression linéaire (Ridge)** : somme pondérée des variables ; Ridge limite la taille des poids. Simple mais ne sait pas courber.
- **Forêt aléatoire** : 200 arbres de décision, chacun sur un échantillon différent ; on moyenne. La moyenne réduit les erreurs individuelles.
- **Gradient boosting** : des petits arbres ajoutés un par un, chacun corrigeant l'erreur des précédents, à petits pas.
- **Réseau convolutif** : lit directement les 30 derniers vols et apprend lui-même les motifs.

**Résultat.** Le boosting est retenu. Le réseau fait moins bien sur les 4 jeux en validation, même avec l'âge du moteur en plus : il n'est pas gardé. Peu de moteurs (100 à 260) avantagent les variables construites à la main. Un réseau mieux réglé pourrait sans doute faire mieux : seuls quelques réglages ont été essayés.

## Questions d'entretien
- *Différence forêt / boosting ?* La forêt moyenne des arbres indépendants (réduit la variance) ; le boosting les enchaîne pour corriger les erreurs (réduit le biais).
- *Pourquoi pas de deep learning ?* Essayé, mesuré, moins bon ici. On garde le plus simple qui marche.
- *C'est quoi le surapprentissage ?* Le modèle retient les exemples au lieu de la règle : très bon à l'entraînement, mauvais sur du neuf.
