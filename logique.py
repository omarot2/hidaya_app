import requests
from datetime import datetime, timedelta
from api_aladhan import convertir_gToH, convertir_hToG

MANASIKAT = [
    (1, 1, "Ras Al-Am (Nouvel An Hégirien)"),
    (1, 10, "Ashura"),
    (3, 12, "Mawlid (Naissance du Prophète)"),
    (7, 27, "Al-Isra wa Al-Mi'raj"),
    (9, 1, "Début du Ramadan"),
    (9, 27, "Laylat al-Qadr (probable)"),
    (10, 1, "Aïd al-Fitr"),
    (12, 9, "Jour d'Arafat"),
    (12, 10, "Aïd al-Adha"),
]

def prochaine_priere(prieres):
    maintenant = datetime.now()
    ordre = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]
    for nom in ordre:
        h, m = map(int, prieres[nom].split(":"))
        t = maintenant.replace(hour=h, minute=m, second=0, microsecond=0)
        if t > maintenant:
            return nom, t
    h, m = map(int, prieres["Fajr"].split(":"))
    t = (maintenant + timedelta(days=1)).replace(hour=h, minute=m, second=0, microsecond=0)
    return "Fajr", t

def format_duree(delta):
    total = max(0, int(delta.total_seconds()))
    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60
    return f"{h:02d}:{m:02d}:{s:02d}"

def detecter_position():
    try:
        r = requests.get("https://ipinfo.io/json", timeout=5)
        r.raise_for_status()
        data = r.json()
        loc = data.get("loc", "")
        if "," not in loc:
            return None
        lat, lon = loc.split(",")
        return {
            "lat": float(lat), "lon": float(lon),
            "ville": data.get("city", "?"),
            "region": data.get("region", ""),
            "pays": data.get("country", "?"),
            "fuseau": data.get("timezone", "UTC")
        }
    except Exception:
        return None

def jours_blancs(donnees):
    hijri = convertir_gToH()
    if not hijri:
        return []
    jour_h, mois_h, annee_h = hijri["day"], hijri["month_num"], hijri["year"]
    aujourd_hui = datetime.now().date()
    resultats = []
    for d in [13, 14, 15]:
        if d >= jour_h:
            dt = convertir_hToG(d, mois_h, annee_h)
            if dt:
                jours = (dt.date() - aujourd_hui).days
                resultats.append({
                    "date": dt.strftime("%d/%m/%Y"),
                    "hijri": f"{d} {hijri['month_fr']} {annee_h}",
                    "jours": jours, "nom": f"Jour blanc ({d})"
                })
    if not resultats:
        mois_suiv = mois_h + 1
        annee_suiv = annee_h
        if mois_suiv > 12:
            mois_suiv = 1
            annee_suiv += 1
        for d in [13, 14, 15]:
            dt = convertir_hToG(d, mois_suiv, annee_suiv)
            if dt:
                jours = (dt.date() - aujourd_hui).days
                resultats.append({
                    "date": dt.strftime("%d/%m/%Y"),
                    "hijri": f"{d} mois {mois_suiv} {annee_suiv}",
                    "jours": jours, "nom": f"Jour blanc ({d})"
                })
    return resultats

def get_manasikat_avec_cache(donnees, force_refresh=False):
    cache = donnees.get("cache_manasikat")
    if not force_refresh and cache:
        try:
            ts = datetime.fromisoformat(cache["timestamp"])
            if (datetime.now() - ts).total_seconds() < 86400:
                return cache["liste"]
        except (KeyError, ValueError):
            pass
    hijri_info = convertir_gToH()
    if not hijri_info:
        return cache["liste"] if cache else []
    aujourd_hui = datetime.now().date()
    annee = hijri_info["year"]
    resultats = []
    for mois, jour, nom in MANASIKAT:
        date_g = convertir_hToG(jour, mois, annee)
        if date_g and date_g.date() >= aujourd_hui:
            jours = (date_g.date() - aujourd_hui).days
            resultats.append({"nom": nom, "date": date_g.strftime("%d/%m/%Y"), "jours": jours})
        else:
            date_g2 = convertir_hToG(jour, mois, annee + 1)
            if date_g2:
                jours = (date_g2.date() - aujourd_hui).days
                resultats.append({"nom": nom, "date": date_g2.strftime("%d/%m/%Y"), "jours": jours})
    resultats.sort(key=lambda x: x["jours"])
    donnees["cache_manasikat"] = {"timestamp": datetime.now().isoformat(), "liste": resultats}
    return resultats