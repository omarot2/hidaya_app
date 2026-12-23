import requests
import urllib3
from datetime import datetime

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://api.aladhan.com/v1"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    "Accept": "application/json",
}

def _get_json(endpoint, params=None, timeout=15):
    try:
        r = requests.get(
            f"{BASE_URL}{endpoint}",
            params=params,
            headers=HEADERS,
            timeout=timeout,
            verify=False,
        )
        r.raise_for_status()
        data = r.json()
        if isinstance(data, dict) and data.get("code") == 200:
            return data
    except Exception as e:
        print(f"[Aladhan] Erreur réseau: {e}")
    return None

def _nom_mois(mois_dict):
    """Récupère le nom du mois hégirien (fr sinon en sinon ar)."""
    if not isinstance(mois_dict, dict):
        return str(mois_dict)
    return (
        mois_dict.get("fr")
        or mois_dict.get("en")
        or mois_dict.get("ar")
        or str(mois_dict.get("number", "?"))
    )

def _parser_reponse(data, ville_fallback="?"):
    infos = data["data"]
    t = infos["timings"]
    prieres = {
        c: t[c].split(" ")[0]
        for c in ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]
    }
    h = infos["date"]["hijri"]
    g = infos["date"]["gregorian"]
    mois = h.get("month", {})
    return {
        "ville": infos["meta"].get("city") or ville_fallback,
        "pays": infos["meta"].get("country", "?"),
        "fuseau": infos["meta"].get("timezone", "UTC"),
        "lat": float(infos["meta"].get("latitude") or 0),
        "lon": float(infos["meta"].get("longitude") or 0),
        "date_hijri": f"{h['day']} {_nom_mois(mois)} {h['year']}",
        "hijri_raw": {
            "day": int(h["day"]),
            "month_num": int(mois.get("number", 0)),
            "year": int(h["year"]),
            "month_fr": _nom_mois(mois),
            "month_ar": mois.get("ar", _nom_mois(mois)),
        },
        "date_greg": g["date"],
        "prieres": prieres,
    }

def recuperer_mouaqit_coords(lat, lon, methode=3):
    data = _get_json("/timings", params={"latitude": lat, "longitude": lon, "method": methode})
    if not data:
        return None
    try:
        return _parser_reponse(data)
    except Exception as e:
        print(f"[Aladhan] Erreur parsing timings: {e}")
        return None

def recuperer_mouaqit_ville(ville, pays="Tunisia"):
    data = _get_json("/timingsByCity", params={"city": ville, "country": pays, "method": 3})
    if not data:
        return None
    try:
        return _parser_reponse(data, ville.capitalize())
    except Exception as e:
        print(f"[Aladhan] Erreur parsing ville: {e}")
        return None

def recuperer_qibla_coords(lat, lon):
    data = _get_json(f"/qibla/{lat}/{lon}")
    if not data:
        return None
    try:
        return {"direction": round(data["data"]["direction"], 2), "lat": lat, "lon": lon}
    except Exception as e:
        print(f"[Aladhan] Erreur qibla: {e}")
        return None

def convertir_gToH(date_greg=None):
    if date_greg is None:
        date_greg = datetime.now().strftime("%d-%m-%Y")
    data = _get_json("/gToH", params={"date": date_greg})
    if not data:
        return None
    try:
        h = data["data"]["hijri"]
        g = data["data"]["gregorian"]
        mois = h.get("month", {})
        return {
            "hijri": f"{h['day']} {_nom_mois(mois)} {h['year']}",
            "hijri_ar": f"{h['day']} {mois.get('ar', _nom_mois(mois))} {h['year']}",
            "greg": g["date"],
            "day": int(h["day"]),
            "month_num": int(mois.get("number", 0)),
            "month_fr": _nom_mois(mois),
            "year": int(h["year"]),
        }
    except Exception as e:
        print(f"[Aladhan] Erreur gToH: {e}")
        return None

def convertir_hToG(jour_h, mois_h, annee_h):
    date_str = f"{jour_h:02d}-{mois_h:02d}-{annee_h}"
    data = _get_json("/hToG", params={"date": date_str})
    if not data:
        return None
    try:
        g = data["data"]["gregorian"]
        return datetime.strptime(g["date"], "%d-%m-%Y")
    except Exception as e:
        print(f"[Aladhan] Erreur hToG: {e}")
        return None