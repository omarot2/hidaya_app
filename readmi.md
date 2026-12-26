# Al-Hidaya — Application Islamique (Python / Streamlit)

## Description
Application Python interactive (web / mobile) qui interroge des APIs publiques gratuites (sans clé), enregistre les données dans un fichier JSON et les réutilise au démarrage :
- 🕌 Horaires de prière mondiaux (Aladhan API)
- 🧭 Direction de la Qibla (boussole temps réel + capteur mobile)
- 📅 Date hégirienne, occasions islamiques et jours blancs (Ayyam al-Bid)
- 🕌 Mosquées proches (Overpass API / OpenStreetMap)
- 📖 Recherche dans le Coran + audio (AlQuran Cloud API)
- ☪️ 99 Noms d'Allah, Adhkar et compteur Tasbih
- 📍 Sélecteur géographique 5 étapes (Continent → Pays → Gouvernorat → Délégation) avec les 24 gouvernorats et 264 délégations de Tunisie + recherche libre mondiale
- 💾 Persistance dans `mes_donnees.json` + cache hors-ligne
- 🖥️ Menu console alternatif (`console_menu.py`)

## Prérequis
```bash
pip install -r requirements.txt