# -*- coding: utf-8 -*-
from tunisia_data import TUNISIE

# ===== AFRIQUE (Tunisie vient de tunisia_data.py) =====
AFRIQUE = {
    "Tunisie": TUNISIE,
    "Algérie": {"Alger": {"Alger": (36.7538, 3.0588)}, "Oran": {"Oran": (35.6971, -0.6308)}, "Constantine": {"Constantine": (36.3650, 6.6147)}, "Annaba": {"Annaba": (36.9000, 7.7667)}},
    "Maroc": {"Rabat": {"Rabat": (34.0209, -6.8416)}, "Casablanca": {"Casablanca": (33.5731, -7.5898)}, "Marrakech": {"Marrakech": (31.6295, -7.9811)}, "Fès": {"Fès": (34.0331, -5.0003)}},
    "Libye": {"Tripoli": {"Tripoli": (32.8872, 13.1913)}, "Benghazi": {"Benghazi": (32.1167, 20.0667)}, "Misrata": {"Misrata": (32.3754, 15.0925)}},
    "Égypte": {"Le Caire": {"Le Caire": (30.0444, 31.2357)}, "Alexandrie": {"Alexandrie": (31.2001, 29.9187)}, "Louxor": {"Louxor": (25.6872, 32.6396)}},
    "Sénégal": {"Dakar": {"Dakar": (14.7167, -17.4677)}},
    "Côte d'Ivoire": {"Abidjan": {"Abidjan": (5.3600, -4.0083)}},
    "Mali": {"Bamako": {"Bamako": (12.6392, -8.0029)}},
    "Niger": {"Niamey": {"Niamey": (13.5116, 2.1254)}},
    "Nigeria": {"Lagos": {"Lagos": (6.5244, 3.3792)}, "Abuja": {"Abuja": (9.0765, 7.3986)}},
    "Cameroun": {"Yaoundé": {"Yaoundé": (3.8480, 11.5021)}, "Douala": {"Douala": (4.0511, 9.7679)}},
    "Kenya": {"Nairobi": {"Nairobi": (-1.2921, 36.8219)}},
    "Éthiopie": {"Addis-Abeba": {"Addis-Abeba": (9.0300, 38.7400)}},
    "Afrique du Sud": {"Johannesburg": {"Johannesburg": (-26.2041, 28.0473)}, "Le Cap": {"Le Cap": (-33.9249, 18.4241)}},
    "Mauritanie": {"Nouakchott": {"Nouakchott": (18.0735, -15.9582)}},
    "Soudan": {"Khartoum": {"Khartoum": (15.5007, 32.5599)}},
}

# ===== EUROPE =====
EUROPE = {
    "France": {
        "Île-de-France": {"Paris": (48.8566, 2.3522), "Versailles": (48.8014, 2.1301)},
        "Provence": {"Marseille": (43.2965, 5.3698), "Nice": (43.7102, 7.2620)},
        "Auvergne-Rhône-Alpes": {"Lyon": (45.7640, 4.8357), "Grenoble": (45.1885, 5.7245)},
        "Occitanie": {"Toulouse": (43.6047, 1.4442), "Montpellier": (43.6108, 3.8767)},
    },
    "Allemagne": {"Berlin": {"Berlin": (52.5200, 13.4050)}, "Bavière": {"Munich": (48.1351, 11.5820)}, "Hesse": {"Francfort": (50.1109, 8.6821)}},
    "Italie": {"Lazio": {"Rome": (41.9028, 12.4964)}, "Lombardie": {"Milan": (45.4642, 9.1900)}, "Campanie": {"Naples": (40.8518, 14.2681)}},
    "Espagne": {"Madrid": {"Madrid": (40.4168, -3.7038)}, "Catalogne": {"Barcelone": (41.3874, 2.1686)}, "Andalousie": {"Séville": (37.3891, -5.9845)}},
    "Royaume-Uni": {"Angleterre": {"Londres": (51.5074, -0.1278), "Manchester": (53.4808, -2.2426)}, "Écosse": {"Édimbourg": (55.9533, -3.1883)}},
    "Belgique": {"Bruxelles": {"Bruxelles": (50.8503, 4.3517)}, "Anvers": {"Anvers": (51.2194, 4.4025)}},
    "Suisse": {"Genève": {"Genève": (46.2044, 6.1432)}, "Zurich": {"Zurich": (47.3769, 8.5417)}},
    "Pays-Bas": {"Amsterdam": {"Amsterdam": (52.3676, 4.9041)}, "Rotterdam": {"Rotterdam": (51.9244, 4.4777)}},
    "Suède": {"Stockholm": {"Stockholm": (59.3293, 18.0686)}},
    "Norvège": {"Oslo": {"Oslo": (59.9139, 10.7522)}},
    "Portugal": {"Lisbonne": {"Lisbonne": (38.7223, -9.1393)}, "Porto": {"Porto": (41.1579, -8.6291)}},
    "Grèce": {"Athènes": {"Athènes": (37.9838, 23.7275)}},
    "Pologne": {"Varsovie": {"Varsovie": (52.2297, 21.0122)}},
    "Autriche": {"Vienne": {"Vienne": (48.2082, 16.3738)}},
    "Russie": {"Moscou": {"Moscou": (55.7558, 37.6173)}},
}

# ===== ASIE + AMÉRIQUES + OCÉANIE =====
ASIE = {
    "Arabie Saoudite": {"La Mecque": {"Makkah": (21.4225, 39.8262)}, "Médine": {"Médine": (24.4672, 39.6111)}, "Riyad": {"Riyad": (24.7136, 46.6753)}, "Djeddah": {"Djeddah": (21.4858, 39.1925)}},
    "Émirats Arabes Unis": {"Dubaï": {"Dubaï": (25.2048, 55.2708)}, "Abu Dhabi": {"Abu Dhabi": (24.4539, 54.3773)}},
    "Qatar": {"Doha": {"Doha": (25.2854, 51.5310)}},
    "Koweït": {"Koweït City": {"Koweït City": (29.3759, 47.9774)}},
    "Turquie": {"Istanbul": {"Istanbul": (41.0082, 28.9784)}, "Ankara": {"Ankara": (39.9334, 32.8597)}, "Izmir": {"Izmir": (38.4237, 27.1428)}},
    "Jordanie": {"Amman": {"Amman": (31.9454, 35.9284)}},
    "Liban": {"Beyrouth": {"Beyrouth": (33.8938, 35.5018)}},
    "Palestine": {"Jérusalem": {"Jérusalem": (31.7683, 35.2137)}, "Gaza": {"Gaza": (31.5017, 34.4668)}},
    "Irak": {"Bagdad": {"Bagdad": (33.3152, 44.3661)}},
    "Syrie": {"Damas": {"Damas": (33.5138, 36.2765)}},
    "Indonésie": {"Jakarta": {"Jakarta": (-6.2088, 106.8456)}, "Surabaya": {"Surabaya": (-7.2575, 112.7521)}},
    "Malaisie": {"Kuala Lumpur": {"Kuala Lumpur": (3.1390, 101.6869)}},
    "Pakistan": {"Karachi": {"Karachi": (24.8607, 67.0011)}, "Lahore": {"Lahore": (31.5204, 74.3587)}},
    "Inde": {"New Delhi": {"New Delhi": (28.6139, 77.2090)}, "Mumbai": {"Mumbai": (19.0760, 72.8777)}},
    "Chine": {"Pékin": {"Pékin": (39.9042, 116.4074)}, "Shanghai": {"Shanghai": (31.2304, 121.4737)}},
    "Japon": {"Tokyo": {"Tokyo": (35.6762, 139.6503)}, "Osaka": {"Osaka": (34.6937, 135.5023)}},
    "Corée du Sud": {"Séoul": {"Séoul": (37.5665, 126.9780)}},
    "Iran": {"Téhéran": {"Téhéran": (35.6892, 51.3890)}},
}

AMERIQUE_NORD = {
    "Canada": {"Québec": {"Montréal": (45.5017, -73.5673), "Québec": (46.8139, -71.2080)}, "Ontario": {"Toronto": (43.6532, -79.3832), "Ottawa": (45.4215, -75.6972)}},
    "États-Unis": {
        "New York": {"New York": (40.7128, -74.0060)},
        "Californie": {"Los Angeles": (34.0522, -118.2437), "San Francisco": (37.7749, -122.4194)},
        "Floride": {"Miami": (25.7617, -80.1918)},
        "Texas": {"Houston": (29.7604, -95.3698)},
        "Illinois": {"Chicago": (41.8781, -87.6298)},
    },
    "Mexique": {"Mexico": {"Mexico": (19.4326, -99.1332)}, "Guadalajara": {"Guadalajara": (20.6597, -103.3496)}},
}

AMERIQUE_SUD = {
    "Brésil": {"Rio de Janeiro": {"Rio": (-22.9068, -43.1729)}, "São Paulo": {"São Paulo": (-23.5505, -46.6333)}},
    "Argentine": {"Buenos Aires": {"Buenos Aires": (-34.6037, -58.3816)}},
    "Chili": {"Santiago": {"Santiago": (-33.4489, -70.6693)}},
    "Colombie": {"Bogota": {"Bogota": (4.7110, -74.0721)}},
}

OCEANIE = {
    "Australie": {"Sydney": {"Sydney": (-33.8688, 151.2093)}, "Melbourne": {"Melbourne": (-37.8136, 144.9631)}},
    "Nouvelle-Zélande": {"Auckland": {"Auckland": (-36.8485, 174.7633)}},
}

# ===== DICTIONNAIRE GLOBAL =====
MONDE = {
    "🌍 Afrique": AFRIQUE,
    "🌍 Europe": EUROPE,
    "🌏 Asie": ASIE,
    "🌎 Amérique du Nord": AMERIQUE_NORD,
    "🌎 Amérique du Sud": AMERIQUE_SUD,
    "🌏 Océanie": OCEANIE,
}