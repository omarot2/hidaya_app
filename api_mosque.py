import requests
from math import radians, sin, cos, sqrt, atan2

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

def _haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    phi1, phi2 = radians(lat1), radians(lat2)
    dphi = radians(lat2 - lat1)
    dlam = radians(lon2 - lon1)
    a = sin(dphi/2)**2 + cos(phi1)*cos(phi2)*sin(dlam/2)**2
    return 2 * R * atan2(sqrt(a), sqrt(1-a))

def trouver_mosquees_proches(lat, lon, rayon=3000):
    query = f"""
    [out:json][timeout:25];
    (
      node["amenity"="place_of_worship"]["religion"="muslim"](around:{rayon},{lat},{lon});
      way["amenity"="place_of_worship"]["religion"="muslim"](around:{rayon},{lat},{lon});
      relation["amenity"="place_of_worship"]["religion"="muslim"](around:{rayon},{lat},{lon});
    );
    out center 30;
    """
    try:
        r = requests.post(OVERPASS_URL, data={"data": query}, timeout=30)
        r.raise_for_status()
        data = r.json()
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
                "lat": mlat, "lon": mlon,
                "distance_m": int(dist),
                "adresse": tags.get("addr:street", "") or tags.get("addr:full", ""),
                "site": tags.get("website", ""),
                "telephone": tags.get("phone", "")
            })
        mosquees.sort(key=lambda x: x["distance_m"])
        return mosquees
    except Exception:
        return []