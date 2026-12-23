import requests

BASE_ALADHAN = "https://api.aladhan.com/v1"

ADHKAR = {
    "Matin": [
        {"texte": "أَصْبَحْنَا وَأَصْبَحَ الْمُلْكُ لِلَّهِ، وَالْحَمْدُ لِلَّهِ", "repetition": 1, "source": "Muslim"},
        {"texte": "سُبْحَانَ اللَّهِ وَبِحَمْدِهِ", "repetition": 100, "source": "Muslim"},
        {"texte": "بِسْمِ اللَّهِ الَّذِي لَا يَضُرُّ مَعَ اسْمِهِ شَيْءٌ فِي الْأَرْضِ وَلَا فِي السَّمَاءِ", "repetition": 3, "source": "Abu Dawud"},
    ],
    "Soir": [
        {"texte": "أَمْسَيْنَا وَأَمْسَى الْمُلْكُ لِلَّهِ، وَالْحَمْدُ لِلَّهِ", "repetition": 1, "source": "Muslim"},
        {"texte": "اللَّهُمَّ بِكَ أَمْسَيْنَا، وَبِكَ أَصْبَحْنَا، وَبِكَ نَحْيَا، وَبِكَ نَمُوتُ", "repetition": 1, "source": "Tirmidhi"},
    ],
    "Après prière": [
        {"texte": "أَسْتَغْفِرُ اللَّهَ", "repetition": 3, "source": "Muslim"},
        {"texte": "سُبْحَانَ اللَّهِ", "repetition": 33, "source": "Muslim"},
        {"texte": "الْحَمْدُ لِلَّهِ", "repetition": 33, "source": "Muslim"},
        {"texte": "اللَّهُ أَكْبَرُ", "repetition": 33, "source": "Muslim"},
    ],
    "Sommeil": [
        {"texte": "بِاسْمِكَ اللَّهُمَّ أَمُوتُ وَأَحْيَا", "repetition": 1, "source": "Bukhari"},
    ],
    "Réveil": [
        {"texte": "الْحَمْدُ لِلَّهِ الَّذِي أَحْيَانَا بَعْدَ مَا أَمَاتَنَا وَإِلَيْهِ النُّشُورُ", "repetition": 1, "source": "Bukhari"},
    ],
    "Voyage": [
        {"texte": "سُبْحَانَ الَّذِي سَخَّرَ لَنَا هَذَا وَمَا كُنَّا لَهُ مُقْرِنِينَ وَإِنَّا إِلَى رَبِّنَا لَمُنْقَلِبُونَ", "repetition": 1, "source": "Muslim"},
    ],
}

def get_asma_alhusna():
    try:
        r = requests.get(f"{BASE_ALADHAN}/asmaAlHusna", timeout=10)
        r.raise_for_status()
        data = r.json()
        if data.get("code") != 200:
            return []
        return [{
            "numero": item["number"],
            "nom_ar": item["name"],
            "nom_en": item.get("en", {}).get("name", ""),
            "signification": item.get("en", {}).get("meaning", "")
        } for item in data["data"]]
    except Exception:
        return []