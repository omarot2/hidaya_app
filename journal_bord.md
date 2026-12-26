# Journal de bord — Projet Al-Hidaya

- **Répartition** : Travail individuel (à valider avec l'enseignant) — conception, API, stockage JSON, interface Streamlit, tests, déploiement.
- **Difficulté 1** : `pip install streamlit` échouait (`No matching distribution found`) → cause : Python 3.15.2 trop récent → solution : installation de Python 3.12.7 en parallèle et utilisation de `py -3.12 -m pip install`.
- **Difficulté 2** : `[Aladhan] Erreur parsing timings: 'fr'` → cause : champ français du mois hégirien absent selon la réponse → solution : fonction `_nom_mois()` avec fallback fr → en → ar + en-têtes `User-Agent` + `verify=False`.
- **Difficulté 3** : Boutons Comparer / Rechercher / Mosquées ne renvoyaient rien → cause : `st_autorefresh` rechargeait toute la page chaque seconde → solution : suppression de l'auto-refresh global, remplacement par `@st.fragment(run_every="1s")` uniquement pour le compte à rebours, et stockage des résultats dans `st.session_state`.
- **Difficulté 4** : Localisation IP donnait Enfidha au lieu de Reqada/Gafsa → cause : IP du fournisseur d'accès → solution : sélecteur géographique 5 étapes (24 gouvernorats + 264 délégations) + GPS navigateur.
- **Difficulté 5** : Indentation `NameError: prieres_ordre is not defined` dans Streamlit → cause : bloc sorti du `else:` → solution : correction de l'indentation et test local.
- **Choix techniques** : Streamlit (interface web + mobile), format JSON (`mes_donnees.json`), APIs gratuites sans clé (Aladhan, AlQuran Cloud, Overpass/OSM, Open-Meteo, ipinfo.io).
- **Avec plus de temps** : notifications push mobiles, calcul 100% hors-ligne avec `praytime`, choix de récitateurs audio multiples, historique de lecture.