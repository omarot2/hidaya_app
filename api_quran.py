import requests

BASE = "https://api.alquran.cloud/v1"

def rechercher(terme):
    terme = terme.strip()
    if not terme:
        return []
    try:
        r = requests.get(f"{BASE}/search/{terme}/all/ar", timeout=15)
        r.raise_for_status()
        data = r.json()
        if data.get("code") != 200:
            return []
        return [{
            "surah": m["surah"]["number"],
            "surah_name": m["surah"]["name"],
            "surah_en": m["surah"]["englishName"],
            "ayah": m["numberInSurah"],
            "text": m["text"]
        } for m in data["data"]["matches"][:20]]
    except Exception:
        return []

def get_surah(numero):
    try:
        r = requests.get(f"{BASE}/surah/{numero}/ar", timeout=15)
        r.raise_for_status()
        data = r.json()
        if data.get("code") != 200:
            return None
        s = data["data"]
        return {
            "numero": s["number"], "nom": s["name"], "nom_en": s["englishName"],
            "nb_ayahs": s["numberOfAyahs"],
            "ayahs": [{"num": a["numberInSurah"], "text": a["text"]} for a in s["ayahs"]]
        }
    except Exception:
        return None

def lister_sourates():
    try:
        r = requests.get(f"{BASE}/surah", timeout=15)
        r.raise_for_status()
        data = r.json()
        if data.get("code") != 200:
            return []
        return [{"numero": s["number"], "nom": s["name"],
                 "nom_en": s["englishName"], "nb_ayahs": s["numberOfAyahs"]} 
                for s in data["data"]]
    except Exception:
        return []

def audio_ayah(surah, ayah, reciteur="ar.alafasy"):
    return f"https://cdn.islamic.network/quran/audio/128/{reciteur}/{surah}:{ayah}.mp3"