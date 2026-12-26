# -*- coding: utf-8 -*-
"""
Al-Hidaya — Menu Console complet (miroir de app.py)
Lancement : py -3.12 console_menu.py
"""
import time
from datetime import datetime

from storage import charger_donnees, sauvegarder_donnees
from api_aladhan import (recuperer_mouaqit_coords, recuperer_mouaqit_ville,
                         recuperer_qibla_coords, convertir_gToH)
from api_quran import rechercher, get_surah, lister_sourates, audio_ayah
from api_extras import get_asma_alhusna, ADHKAR
from api_mosque import trouver_mosquees_proches
from logique import (prochaine_priere, format_duree, detecter_position,
                     jours_blancs, get_manasikat_avec_cache)
from villes_data import MONDE


# ================= HELPERS =================

def _titre(txt):
    print("\n" + "=" * 60)
    print(f"  {txt}")
    print("=" * 60)


def _demander_int(prompt, min_v, max_v):
    try:
        v = int(input(prompt).strip())
        if min_v <= v <= max_v:
            return v
    except ValueError:
        pass
    print(f"[Erreur] Entrez un nombre entre {min_v} et {max_v}.")
    return None


def _get_position(donnees):
    p = donnees.get("position_actuelle")
    if not p:
        print("⚠️ Aucune position définie. Utilisez le menu 'Changer de localisation'.")
        return None
    return p


# ================= LOCALISATION =================

def _selection_hierarchique(donnees):
    continents = list(MONDE.keys())
    print("\nContinents :")
    for i, c in enumerate(continents, 1):
        print(f"  {i}. {c}")
    i_c = _demander_int("Continent : ", 1, len(continents))
    if not i_c:
        return
    continent = continents[i_c - 1]
    pays_dict = MONDE[continent]

    pays_liste = list(pays_dict.keys())
    print(f"\nPays ({continent}) :")
    for i, p in enumerate(pays_liste, 1):
        print(f"  {i}. {p}")
    i_p = _demander_int("Pays : ", 1, len(pays_liste))
    if not i_p:
        return
    pays = pays_liste[i_p - 1]
    regions_dict = pays_dict[pays]

    regions_liste = list(regions_dict.keys())
    print(f"\nRégions / Gouvernorats ({pays}) :")
    for i, r in enumerate(regions_liste, 1):
        print(f"  {i}. {r}")
    i_r = _demander_int("Région : ", 1, len(regions_liste))
    if not i_r:
        return
    region = regions_liste[i_r - 1]
    villes_dict = regions_dict[region]

    villes_liste = list(villes_dict.keys())
    print(f"\nVilles / Délégations ({region}) :")
    for i, v in enumerate(villes_liste, 1):
        print(f"  {i}. {v}")
    i_v = _demander_int("Ville : ", 1, len(villes_liste))
    if not i_v:
        return
    ville = villes_liste[i_v - 1]
    lat, lon = villes_dict[ville]

    donnees["position_actuelle"] = {
        "lat": lat, "lon": lon,
        "ville": f"{ville}, {region}",
        "pays": pays, "fuseau": "Local"
    }
    sauvegarder_donnees(donnees)
    print(f"\n✅ Localisation appliquée : {ville} ({region}, {pays}) → {lat:.4f}, {lon:.4f}")


def menu_localisation(donnees):
    while True:
        _titre("📍 Changer de localisation")
        p = donnees.get("position_actuelle")
        if p:
            print(f"Position actuelle : {p.get('ville','?')} ({p.get('lat')}, {p.get('lon')})")
        else:
            print("Aucune position définie.")
        print("\n1. Détecter automatiquement (IP)")
        print("2. Sélection : Continent → Pays → Région → Ville (Tunisie : 24 gouvernorats, 264 délégations)")
        print("3. Entrer coordonnées manuellement (lat, lon)")
        print("4. Retour")
        c = input("Votre choix : ").strip()

        if c == "1":
            print("\nDétection en cours...")
            pos = detecter_position()
            if pos:
                donnees["position_actuelle"] = pos
                sauvegarder_donnees(donnees)
                print(f"✅ {pos.get('ville')}, {pos.get('pays')} ({pos['lat']:.4f}, {pos['lon']:.4f})")
            else:
                print("❌ Détection impossible.")
        elif c == "2":
            _selection_hierarchique(donnees)
        elif c == "3":
            try:
                lat = float(input("Latitude (ex: 34.4250) : ").strip().replace(",", "."))
                lon = float(input("Longitude (ex: 8.7842) : ").strip().replace(",", "."))
                nom = input("Nom du lieu (optionnel) : ").strip() or f"{lat:.4f}, {lon:.4f}"
                donnees["position_actuelle"] = {
                    "lat": lat, "lon": lon, "ville": nom,
                    "pays": "Manuel", "fuseau": "Local"
                }
                sauvegarder_donnees(donnees)
                print(f"✅ Position enregistrée : {nom}")
            except ValueError:
                print("[Erreur] Coordonnées invalides.")
        elif c == "4":
            return
        else:
            print("[Erreur] Choix invalide.")


# ================= PRIÈRES =================

def afficher_mouaqit(donnees):
    p = _get_position(donnees)
    if not p:
        return

    print(f"\nRécupération des horaires pour {p['ville']}...")
    data = recuperer_mouaqit_coords(p["lat"], p["lon"])

    if data is None:
        cache = donnees.get("cache_mouaqit", {}).get(p["ville"])
        if cache:
            print("[Mode hors-ligne] Utilisation du cache local.")
            data = cache
        else:
            print("❌ Impossible de récupérer les horaires.")
            return

    data["ville"] = p.get("ville", data.get("ville", "?"))
    donnees.setdefault("cache_mouaqit", {})[p["ville"]] = data
    donnees["derniere_ville"] = p["ville"]
    sauvegarder_donnees(donnees)

    _titre(f"🕌 {data['ville']} — {data['date_hijri']}")
    print(f"📅 {data.get('date_greg', '?')} · 🌍 {data.get('fuseau', '?')}")

    ordre = [
        ("Fajr", "Aube"),
        ("Sunrise", "Lever du soleil"),
        ("Dhuhr", "Midi"),
        ("Asr", "Après-midi"),
        ("Maghrib", "Coucher"),
        ("Isha", "Nuit"),
    ]
    print("\nHoraires de la journée :")
    for k, desc in ordre:
        v = data["prieres"].get(k, "?")
        print(f"  {k:<8} ({desc:<16}) : {v}")

    nom, t = prochaine_priere(data["prieres"])
    duree = format_duree(t - datetime.now())
    print(f"\n⏳ Prochaine prière : {nom} à {t.strftime('%H:%M')} — dans {duree}")

    notif = donnees["notifications"]
    if notif.get("actif"):
        son = "ON" if notif.get("son", True) else "OFF"
        print(f"🔔 Rappel actif : {notif.get('delai_minutes', 10)} min avant (son {son})")
    else:
        print("🔕 Rappels désactivés")


def surveiller_prochaine_priere(donnees):
    p = _get_position(donnees)
    if not p:
        return

    data = donnees.get("cache_mouaqit", {}).get(p["ville"])
    if not data:
        print("Récupération des horaires...")
        data = recuperer_mouaqit_coords(p["lat"], p["lon"])
        if not data:
            print("❌ Impossible de récupérer les horaires.")
            return
        donnees.setdefault("cache_mouaqit", {})[p["ville"]] = data
        sauvegarder_donnees(donnees)

    nom, t = prochaine_priere(data["prieres"])
    notif = donnees["notifications"]
    actif = notif.get("actif", True)
    delai_min = notif.get("delai_minutes", 10) if actif else -1

    print(f"\n⏳ Surveillance : {nom} à {t.strftime('%H:%M')} (Ctrl+C pour arrêter)")
    if actif:
        print(f"🔔 Rappel : {delai_min} min avant · Son {'ON' if notif.get('son', True) else 'OFF'}")
    else:
        print("🔕 Rappels désactivés (surveillance seule)")
    print()

    deja = False
    try:
        while datetime.now() < t:
            restant = t - datetime.now()
            sec = int(restant.total_seconds())
            marque = "🔔" if (actif and not deja and sec <= delai_min * 60) else "⏳"
            print(f"\r{marque} {nom} dans {format_duree(restant)}   ", end="", flush=True)

            if actif and not deja and sec <= delai_min * 60:
                deja = True
                print(f"\n\n🔔 RAPPEL : {nom} dans {sec // 60} minute(s) !")
                if notif.get("son", True):
                    print("\a", end="", flush=True)
                cle = f"{t.strftime('%Y-%m-%d_%H:%M')}_{nom}"
                notif.setdefault("prieres_notifiees", [])
                if cle not in notif["prieres_notifiees"]:
                    notif["prieres_notifiees"].append(cle)
                sauvegarder_donnees(donnees)
                print("(Surveillance continue jusqu'à l'heure exacte...)")
            time.sleep(1)

        print(f"\n\n🕌 Il est l'heure de {nom} !")
        if notif.get("son", True):
            print("\a\a\a", end="", flush=True)
    except KeyboardInterrupt:
        print("\n[Surveillance arrêtée]")


# ================= MONDE =================

def menu_monde(donnees):
    _titre("🌍 Comparer les horaires entre villes")
    print("Entrez plusieurs villes (format : Ville, Pays), une par ligne.")
    print("Exemple : Tunis, Tunisia / Paris, France / Makkah, Saudi Arabia")
    print("Ligne vide pour terminer.\n")

    villes = []
    while True:
        ligne = input(f"Ville {len(villes) + 1} : ").strip()
        if not ligne:
            break
        villes.append(ligne)
    if not villes:
        print("Aucune ville.")
        return

    resultats = []
    for v in villes:
        if "," in v:
            nom_v, pays_v = [x.strip() for x in v.split(",", 1)]
        else:
            nom_v, pays_v = v, ""
        print(f"  → {nom_v}...")
        d = recuperer_mouaqit_ville(nom_v, pays_v) if pays_v else recuperer_mouaqit_ville(nom_v)
        if d:
            resultats.append(d)
        else:
            print(f"    ❌ Impossible pour {v}")

    if not resultats:
        return

    print("\n" + "-" * 84)
    print(f"{'Ville':<30} {'Fajr':<7} {'Dhuhr':<7} {'Asr':<7} {'Maghrib':<8} {'Isha':<7}")
    print("-" * 84)
    for d in resultats:
        nom = f"{d['ville']}, {d['pays']}"[:29]
        p = d["prieres"]
        print(f"{nom:<30} {p['Fajr']:<7} {p['Dhuhr']:<7} {p['Asr']:<7} {p['Maghrib']:<8} {p['Isha']:<7}")
    print("-" * 84)


# ================= QIBLA =================

def menu_qibla(donnees):
    _titre("🧭 Direction de la Qibla")
    p = _get_position(donnees)
    if not p:
        return

    print(f"Position : {p['ville']} ({p['lat']:.4f}, {p['lon']:.4f})")
    data = recuperer_qibla_coords(p["lat"], p["lon"])
    if not data:
        print("❌ Impossible de calculer la Qibla.")
        return

    angle = data["direction"]
    print(f"\n🧭 Angle depuis le Nord (sens horaire) : {angle}°")
    if angle < 80:
        print("👉 Orientation approximative : Nord-Est")
    elif 80 <= angle < 100:
        print("👉 Orientation approximative : Est")
    elif 100 <= angle < 130:
        print("👉 Orientation approximative : Est-Sud-Est (≈ Sud-Est)")
    elif 130 <= angle < 180:
        print("👉 Orientation approximative : Sud-Est")
    else:
        print("👉 Orientation approximative : Sud / Sud-Ouest")
    print("\n💡 Nord = 0°, Est = 90°, Sud = 180°, Ouest = 270°.")
    # ================= HÉGIRE =================

def menu_hijri(donnees):
    while True:
        _titre("📅 Date Hégirienne, Occasions & Jours Blancs")
        print("1. Date hégirienne d'aujourd'hui")
        print("2. Convertir une date grégorienne → hégirienne")
        print("3. Occasions islamiques à venir")
        print("4. Jours blancs (Ayyam al-Bid : 13, 14, 15)")
        print("5. Retour")
        c = input("Votre choix : ").strip()

        if c == "1":
            h = convertir_gToH()
            if h:
                print(f"\n🗓️  Grégorien : {h['greg']}")
                print(f"🌙 Hégirien  : {h['hijri']}")
                print(f"   Arabe     : {h['hijri_ar']}")
            else:
                print("❌ Impossible.")
        elif c == "2":
            d = input("Date grégorienne (JJ-MM-AAAA) : ").strip()
            h = convertir_gToH(d) if d else None
            if h:
                print(f"\n🌙 {h['hijri']} ({h['hijri_ar']})")
            else:
                print("❌ Date invalide.")
        elif c == "3":
            print("\nCalcul des occasions (~5-15s)...")
            liste = get_manasikat_avec_cache(donnees, force_refresh=True)
            sauvegarder_donnees(donnees)
            if not liste:
                print("Aucune occasion trouvée.")
            else:
                print(f"\n📿 Prochaines occasions ({len(liste)}) :")
                for o in liste:
                    if o["jours"] == 0:
                        print(f"  ⭐ {o['nom']:<38} {o['date']}  AUJOURD'HUI")
                    else:
                        print(f"  • {o['nom']:<38} {o['date']}  dans {o['jours']} jour(s)")
        elif c == "4":
            print("\nCalcul des jours blancs...")
            blancs = jours_blancs(donnees)
            if not blancs:
                print("Impossible de calculer.")
            else:
                print("\n🌕 Prochains jours blancs :")
                for b in blancs:
                    if b["jours"] == 0:
                        print(f"  ⭐ {b['nom']:<20} AUJOURD'HUI · {b['date']} ({b['hijri']})")
                    else:
                        print(f"  🌕 {b['nom']:<20} dans {b['jours']} j · {b['date']} ({b['hijri']})")
        elif c == "5":
            return
        else:
            print("[Erreur] Choix invalide.")


# ================= MOSQUÉES =================

def menu_mosquees(donnees):
    _titre("🕌 Mosquées proches")
    p = _get_position(donnees)
    if not p:
        return

    r = _demander_int("Rayon en mètres (500-20000, ex: 5000) : ", 500, 20000)
    if not r:
        return

    print(f"\nRecherche dans un rayon de {r}m autour de {p['ville']}...")
    print("(peut prendre 5-15 secondes)")
    mosq = trouver_mosquees_proches(p["lat"], p["lon"], r)

    if not mosq:
        print("❌ Aucune mosquée trouvée (ou API Overpass inaccessible).")
        print("💡 Essayez un rayon plus grand (8000-10000m).")
        return

    print(f"\n✅ {len(mosq)} mosquée(s) trouvée(s) :")
    for i, m in enumerate(mosq[:25], 1):
        dist = f"{m['distance_m']} m" if m["distance_m"] < 1000 else f"{m['distance_m'] / 1000:.2f} km"
        print(f"\n  {i}. {m['nom']}  ({dist})")
        print(f"     📍 {m['lat']:.5f}, {m['lon']:.5f}")
        if m.get("adresse"):
            print(f"     🏠 {m['adresse']}")
        if m.get("telephone"):
            print(f"     📞 {m['telephone']}")
        print(f"     🗺️  https://www.google.com/maps?q={m['lat']},{m['lon']}")


# ================= CORAN =================

def menu_coran(donnees):
    while True:
        _titre("📖 Coran — Recherche, Sourates & Audio")
        print("1. Rechercher un mot-clé (arabe)")
        print("2. Lire une sourate complète")
        print("3. Lister les 114 sourates")
        print("4. Mes versets favoris")
        print("5. Retour")
        c = input("Votre choix : ").strip()

        if c == "1":
            terme = input("Mot-clé arabe (ex: الصبر, الرحمن, يوسف) : ").strip()
            if not terme:
                continue
            print("\nRecherche...")
            res = rechercher(terme)
            if not res:
                print("Aucun résultat.")
                continue
            print(f"✅ {len(res)} résultat(s)")
            for i, r in enumerate(res, 1):
                print(f"\n  [{i}] 📖 {r['surah_name']} ({r['surah_en']}) — Sourate {r['surah']}, verset {r['ayah']}")
                print(f"      {r['text'][:200]}")
                print(f"      🎧 {audio_ayah(r['surah'], r['ayah'])}")

            ch = input("\nAjouter un verset aux favoris ? (numéro / Entrée pour annuler) : ").strip()
            if ch.isdigit() and 1 <= int(ch) <= len(res):
                r = res[int(ch) - 1]
                fav = donnees.setdefault("ayas_favorites", [])
                entree = {
                    "surah": r["surah"], "surah_name": r["surah_name"],
                    "ayah": r["ayah"], "text": r["text"]
                }
                if entree not in fav:
                    fav.append(entree)
                    sauvegarder_donnees(donnees)
                    print("⭐ Ajouté aux favoris.")
                else:
                    print("Déjà dans les favoris.")

        elif c == "2":
            n = _demander_int("Numéro de sourate (1-114) : ", 1, 114)
            if not n:
                continue
            print("\nChargement...")
            s = get_surah(n)
            if not s:
                print("❌ Impossible.")
                continue
            print(f"\n=== {s['nom']} ({s['nom_en']}) — {s['nb_ayahs']} versets ===")
            for a in s["ayahs"]:
                print(f"[{a['num']}] {a['text']}")
                if a["num"] % 5 == 0:
                    if input("\n[Entrée] suite / (q) quitter : ").strip().lower() == "q":
                        break
            na = input("\n🎧 Audio d'un verset ? (numéro / Entrée pour non) : ").strip()
            if na.isdigit() and 1 <= int(na) <= s["nb_ayahs"]:
                print(f"🔗 {audio_ayah(s['numero'], int(na))}")

        elif c == "3":
            print("\nChargement de la liste des 114 sourates...")
            liste = lister_sourates()
            if not liste:
                print("❌ Impossible.")
                continue
            for s in liste:
                print(f"  {s['numero']:>3}. {s['nom']:<30} ({s['nom_en']}) — {s['nb_ayahs']} versets")

        elif c == "4":
            fav = donnees.get("ayas_favorites", [])
            if not fav:
                print("Aucun favori.")
                continue
            for i, f in enumerate(fav, 1):
                print(f"\n[{i}] 📖 {f['surah_name']} — verset {f['ayah']}")
                print(f"    {f['text'][:200]}")
            sup = input("\nSupprimer un favori ? (numéro / Entrée pour non) : ").strip()
            if sup.isdigit() and 1 <= int(sup) <= len(fav):
                del fav[int(sup) - 1]
                sauvegarder_donnees(donnees)
                print("🗑️ Supprimé.")

        elif c == "5":
            return
        else:
            print("[Erreur] Choix invalide.")


# ================= EXTRAS =================

def _compteur_tasbih():
    _titre("📿 Compteur Tasbih")
    print("Entrée = +1 · 'r' = réinitialiser · 'q' = quitter\n")
    compteur = 0
    while True:
        ch = input(f"Compteur [{compteur}] — Entrée/+1, r, q : ").strip().lower()
        if ch == "q":
            break
        if ch == "r":
            compteur = 0
            print("→ Réinitialisé.")
        else:
            compteur += 1
    print(f"\nTotal final : {compteur}")


def menu_extras(donnees):
    while True:
        _titre("☪️  Extras — 99 Noms d'Allah, Adhkar, Tasbih")
        print("1. 99 Noms d'Allah")
        print("2. Adhkar (invocations)")
        print("3. Compteur Tasbih")
        print("4. Retour")
        c = input("Votre choix : ").strip()

        if c == "1":
            print("\nChargement des 99 noms...")
            asma = get_asma_alhusna()
            if not asma:
                print("❌ Impossible de charger (API inaccessible).")
                continue
            for item in asma:
                print(f"{item['numero']:>3}. {item['nom_ar']:<20} | {item['nom_en']:<25} | {item['signification']}")

        elif c == "2":
            cats = list(ADHKAR.keys())
            print("\nCatégories :")
            for i, k in enumerate(cats, 1):
                print(f"  {i}. {k}")
            ch = _demander_int("Catégorie : ", 1, len(cats))
            if not ch:
                continue
            cat = cats[ch - 1]
            print(f"\n=== {cat} ===")
            for i, a in enumerate(ADHKAR[cat], 1):
                print(f"\n{i}. {a['texte']}")
                print(f"   → {a['repetition']} fois  ({a['source']})")

        elif c == "3":
            _compteur_tasbih()

        elif c == "4":
            return
        else:
            print("[Erreur] Choix invalide.")


# ================= NOTIFICATIONS =================

def menu_notifications(donnees):
    while True:
        _titre("🔔 Configuration des rappels")
        n = donnees["notifications"]
        print(f"État   : {'✅ ACTIVÉS' if n.get('actif') else '❌ DÉSACTIVÉS'}")
        print(f"Délai  : {n.get('delai_minutes', 10)} minute(s) avant l'adhan")
        print(f"Son    : {'✅ OUI' if n.get('son', True) else '❌ NON'}")
        print("\n1. Activer / Désactiver les rappels")
        print("2. Changer le délai (0-60 min)")
        print("3. Activer / Désactiver le son")
        print("4. Voir l'historique des rappels envoyés")
        print("5. Retour")
        c = input("Votre choix : ").strip()

        if c == "1":
            n["actif"] = not n.get("actif", True)
            sauvegarder_donnees(donnees)
            print(f"→ Rappels {'activés' if n['actif'] else 'désactivés'}")
        elif c == "2":
            val = _demander_int("Délai en minutes (0-60) : ", 0, 60)
            if val is not None:
                n["delai_minutes"] = val
                sauvegarder_donnees(donnees)
                print(f"→ Délai : {val} min")
        elif c == "3":
            n["son"] = not n.get("son", True)
            sauvegarder_donnees(donnees)
            print(f"→ Son {'activé' if n['son'] else 'désactivé'}")
        elif c == "4":
            lst = n.get("prieres_notifiees", [])
            if not lst:
                print("Aucun rappel envoyé.")
            else:
                print("\nRappels envoyés :")
                for x in lst:
                    print(f"  • {x}")
        elif c == "5":
            return
        else:
            print("[Erreur] Choix invalide.")


# ================= FAVORIS =================

def menu_favoris(donnees):
    while True:
        _titre("⭐ Villes favorites")
        fav = donnees.get("villes_favorites", [])
        if not fav:
            print("Aucune ville favorite.")
        else:
            for i, v in enumerate(fav, 1):
                print(f"  {i}. {v}")
        print("\n1. Ajouter une ville")
        print("2. Voir les horaires d'une ville favorite")
        print("3. Supprimer une ville")
        print("4. Retour")
        c = input("Votre choix : ").strip()

        if c == "1":
            v = input("Nom de la ville (ex: Gafsa, Sousse, Paris) : ").strip()
            if v and v not in fav:
                fav.append(v)
                donnees["villes_favorites"] = fav
                sauvegarder_donnees(donnees)
                print(f"✅ '{v}' ajoutée.")
        elif c == "2":
            if not fav:
                continue
            i = _demander_int("Numéro de la ville : ", 1, len(fav))
            if not i:
                continue
            v = fav[i - 1]
            print(f"\nHoraires pour {v}...")
            d = recuperer_mouaqit_ville(v)
            if d:
                print(f"\n🕌 {d['ville']}, {d['pays']} — {d['date_hijri']}")
                for k, val in d["prieres"].items():
                    print(f"  {k:<8} : {val}")
            else:
                print("❌ Impossible de récupérer les horaires.")
        elif c == "3":
            if not fav:
                continue
            i = _demander_int("Numéro à supprimer : ", 1, len(fav))
            if i:
                v = fav.pop(i - 1)
                sauvegarder_donnees(donnees)
                print(f"🗑️ '{v}' supprimée.")
        elif c == "4":
            return
        else:
            print("[Erreur] Choix invalide.")


# ================= MENU PRINCIPAL =================

def menu_principal():
    donnees = charger_donnees()
    while True:
        n = donnees["notifications"]
        etat = f"🔔 {n.get('delai_minutes', 10)}min" if n.get("actif") else "🔕 off"
        p = donnees.get("position_actuelle")
        loc = p.get("ville", "?") if p else "non définie"

        print("\n" + "=" * 60)
        print("        🕌 AL-HIDAYA — Application Islamique (Console)")
        print(f"   📍 {loc}   |   {etat}")
        print("=" * 60)
        print("1. 🕌 Horaires de prière")
        print("2. ⏳ Surveiller la prochaine prière (compte à rebours)")
        print("3. 🌍 Comparer plusieurs villes (Monde)")
        print("4. 🧭 Direction de la Qibla")
        print("5. 📅 Date hégirienne, occasions & jours blancs")
        print("6. 🕌 Mosquées proches")
        print("7. 📖 Coran — recherche & lecture")
        print("8. ☪️  Extras — 99 noms, Adhkar, Tasbih")
        print("9. 📍 Changer de localisation")
        print("10. ⭐ Villes favorites")
        print("11. 🔔 Rappels & notifications")
        print("0. 💾 Sauvegarder & quitter")
        c = input("Votre choix : ").strip()

        if c == "1":
            afficher_mouaqit(donnees)
        elif c == "2":
            surveiller_prochaine_priere(donnees)
        elif c == "3":
            menu_monde(donnees)
        elif c == "4":
            menu_qibla(donnees)
        elif c == "5":
            menu_hijri(donnees)
        elif c == "6":
            menu_mosquees(donnees)
        elif c == "7":
            menu_coran(donnees)
        elif c == "8":
            menu_extras(donnees)
        elif c == "9":
            menu_localisation(donnees)
        elif c == "10":
            menu_favoris(donnees)
        elif c == "11":
            menu_notifications(donnees)
        elif c == "0":
            sauvegarder_donnees(donnees)
            print("\n💾 Données sauvegardées. À bientôt !")
            break
        else:
            print("[Erreur] Choix invalide (0-11).")


if __name__ == "__main__":
    menu_principal()