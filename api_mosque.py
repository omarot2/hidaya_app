import requests
import urllib3
from math import radians, sin, cos, sqrt, atan2

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]

HEADERS = {
    "User-Agent": "AlHidayaApp/1.0 (educational project; contact: student@example.com)",
    "Accept": "application/json",
}

def _haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    phi1, phi2 = radians(lat1), radians(lat2)
    dphi = radians(lat2 - lat1)
    dlam = radians(lon2 - lon1)
    a = sin(dphi / 2) ** 2 + cos(phi1) * cos(phi2) * sin(dlam / 2) ** 2
    return 2 * R * atan2(sqrt(a), sqrt(1 - a))

def trouver_mosquees_proches(lat, lon, rayon=3000):
    # Requête simplifiée : place_of_worship avec religion=muslim (nodes + ways)
    query = f"""
    [out:json][timeout:30];
    (
      node["amenity"="place_of_worship"]["religion"="muslim"](around:{rayon},{lat},{lon});
      way["amenity"="place_of_worship"]["religion"="muslim"](around:{rayon},{lat},{lon});
    );
    out center 40;
    """

    data = None
    last_error = None
    for url in OVERPASS_URLS:
        try:
            print(f"[Mosquées] Essai sur {url} (rayon {rayon}m)...")
            r = requests.post(
                url,
                data={"data": query},
                headers=HEADERS,
                timeout=45,
                verify=False,
            )
            r.raise_for_status()
            data = r.json()
            if isinstance(data, dict) and "elements" in data:
                print(f"[Mosquées] OK sur {url} -> {len(data['elements'])} élément(s)")
                break
            else:
                print(f"[Mosquées] Réponse inattendue sur {url}")
                data = None
        except Exception as e:
            last_error = str(e)
            print(f"[Mosquées] Échec sur {url} -> {e}")
            data = None

    if not data:
        return []

    mosquees = []
    for el in data.get("elements", []):
        tags = el.get("tags", {})
        mlat = el.get("lat") or el.get("center", {}).get("lat")
        mlon = el.get("lon") or el.get("center", {}).get("lon")
        if mlat is None or mlon is None:
            continue
        dist = _haversine(lat, lon, mlat, mlon)
        mosquees.append({
            "nom": tags.get("name", "Mosquée sans nom"),
            "lat": mlat,
            "lon": mlon,
            "distance_m": int(dist),
            "adresse": tags.get("addr:street", "") or tags.get("addr:full", ""),
            "site": tags.get("website", ""),
            "telephone": tags.get("phone", ""),
            "type": tags.get("building", "mosque"),
        })
    mosquees.sort(key=lambda x: x["distance_m"])
    return mosquees