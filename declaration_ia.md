
-  Oui.
- **Pourquoi ?** : Comprendre les réponses JSON des APIs (Aladhan, AlQuran Cloud, Overpass), corriger les bugs (Python 3.15, champ 'fr', indentation, `st_autorefresh`), structurer le code en modules et aider à la rédaction du README.
- **Détail des usages** :
  - L'IA a proposé la structure modulaire (`api_*.py`, `storage.py`, `app.py`) et des blocs `try/except`. J'ai testé chaque endpoint, adapté les messages en français, ajouté le fallback `_nom_mois()`, corrigé l'indentation dans `app.py` et testé en local et sur mobile.
  - L'IA a proposé le code de la boussole HTML/JS et la structure du sélecteur géographique. J'ai vérifié les coordonnées des 24 gouvernorats et 264 délégations de Tunisie et testé l'affichage sur PC et téléphone.
  - L'IA a aidé pour la rédaction du README et du journal de bord ; j'ai adapté le contenu aux bugs réellement rencontrés.
- **Parties écrites par moi-même** : choix du thème, tests des villes tunisiennes, fichier `mes_donnees.json`, tests d'erreurs réseau, déploiement GitHub / Streamlit Cloud et vérification finale du fonctionnement.