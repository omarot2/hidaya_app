import json
import os

FICHIER = "mes_donnees.json"

DONNEES_DEFAUT = {
    "villes_favorites": [],
    "derniere_ville": "Tunis",
    "cache_mouaqit": {},
    "ayas_favorites": [],
    "cache_manasikat": None,
    "cache_asma": None,
    "position_actuelle": None,
    "notifications": {
        "actif": True,
        "delai_minutes": 10,
        "son": True,
        "prieres_notifiees": []
    }
}

def _merge(data, defaults):
    for k, v in defaults.items():
        if k not in data:
            data[k] = v
        elif isinstance(v, dict) and isinstance(data.get(k), dict):
            _merge(data[k], v)
    return data

def _copy(obj):
    return json.loads(json.dumps(obj))

def charger_donnees(chemin=FICHIER):
    if not os.path.exists(chemin):
        return _copy(DONNEES_DEFAUT)
    try:
        with open(chemin, "r", encoding="utf-8") as f:
            data = json.load(f)
            return _merge(data, _copy(DONNEES_DEFAUT)) if isinstance(data, dict) else _copy(DONNEES_DEFAUT)
    except (json.JSONDecodeError, OSError):
        return _copy(DONNEES_DEFAUT)

def sauvegarder_donnees(donnees, chemin=FICHIER):
    try:
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(donnees, f, indent=4, ensure_ascii=False)
    except OSError:
        pass