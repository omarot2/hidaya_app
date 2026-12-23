import streamlit as st
import requests
import urllib3
from villes_data import MONDE

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def _reset_children():
    for k in ["sel_pays", "sel_region", "sel_ville"]:
        if k in st.session_state:
            del st.session_state[k]

def _reset_deep():
    for k in ["sel_region", "sel_ville"]:
        if k in st.session_state:
            del st.session_state[k]

def _reset_ville():
    if "sel_ville" in st.session_state:
        del st.session_state["sel_ville"]

def rechercher_ville_monde(terme):
    """Recherche libre mondiale via Open-Meteo Geocoding API (gratuit, sans clé)."""
    try:
        r = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": terme, "count": 8, "language": "fr", "format": "json"},
            timeout=10,
            verify=False,
        )
        r.raise_for_status()
        data = r.json()
        return data.get("results", [])
    except Exception as e:
        print(f"[Geocoding] Erreur: {e}")
        return []

def render_location_selector(donnees, sauvegarder_donnees):
    """Affiche les 5 étapes de sélection dans la barre latérale."""

    st.subheader("🧭 Choisir la localisation (5 étapes)")

    # 1️⃣ Continent
    continents = list(MONDE.keys())
    idx_c = 0
    if "sel_continent" not in st.session_state:
        st.session_state["sel_continent"] = continents[0]

    continent = st.selectbox(
        "1️⃣ Continent / القارة",
        continents,
        index=continents.index(st.session_state["sel_continent"]) if st.session_state["sel_continent"] in continents else 0,
        key="sel_continent",
        on_change=_reset_children
    )

    # 2️⃣ Pays
    pays_dict = MONDE[continent]
    pays_liste = list(pays_dict.keys())
    # Défaut intelligent : Tunisie si Afrique
    if "sel_pays" not in st.session_state:
        st.session_state["sel_pays"] = "Tunisie" if "Tunisie" in pays_liste else pays_liste[0]

    pays = st.selectbox(
        "2️⃣ Pays / البلد",
        pays_liste,
        index=pays_liste.index(st.session_state["sel_pays"]) if st.session_state["sel_pays"] in pays_liste else 0,
        key="sel_pays",
        on_change=_reset_deep
    )

    # 3️⃣ Région / Gouvernorat
    regions_dict = pays_dict[pays]
    regions_liste = list(regions_dict.keys())
    if "sel_region" not in st.session_state or st.session_state["sel_region"] not in regions_liste:
        st.session_state["sel_region"] = "Kairouan" if "Kairouan" in regions_liste else regions_liste[0]

    region = st.selectbox(
        "3️⃣ Gouvernorat / Région / الولاية",
        regions_liste,
        index=regions_liste.index(st.session_state["sel_region"]) if st.session_state["sel_region"] in regions_liste else 0,
        key="sel_region",
        on_change=_reset_ville
    )

    # 4️⃣ Délégation / Ville
    villes_dict = regions_dict[region]
    villes_liste = list(villes_dict.keys())
    if "sel_ville" not in st.session_state or st.session_state["sel_ville"] not in villes_liste:
        st.session_state["sel_ville"] = "Reqada (Kairouan Sud)" if "Reqada (Kairouan Sud)" in villes_liste else villes_liste[0]

    ville = st.selectbox(
        "4️⃣ Délégation / Ville / المعتمدية",
        villes_liste,
        index=villes_liste.index(st.session_state["sel_ville"]) if st.session_state["sel_ville"] in villes_liste else 0,
        key="sel_ville"
    )

    lat, lon = villes_dict[ville]

    # 5️⃣ Confirmation / Appliquer
    st.markdown("##### 5️⃣ Confirmation & Application")
    st.caption(f"📍 `{ville}` ({region}, {pays}) → `{lat:.4f}, {lon:.4f}`")

    if st.button("✅ Appliquer cette localisation", use_container_width=True, key="btn_apply_loc"):
        st.session_state.position = {
            "lat": lat,
            "lon": lon,
            "ville": f"{ville}, {region}",
            "pays": pays,
            "fuseau": "Local"
        }
        donnees["position_actuelle"] = st.session_state.position
        sauvegarder_donnees(donnees)
        st.success(f"✅ Localisation appliquée : {ville}")
        st.rerun()

    # 🔍 Recherche libre mondiale (pour toute ville hors liste)
    with st.expander("🔍 Recherche libre dans le monde (API)"):
        terme = st.text_input("Nom de la ville (ex: Genève, Madrid, Kuala Lumpur...)", key="geo_search_terme")
        if st.button("🔎 Chercher", key="btn_geo_search") and terme.strip():
            with st.spinner("Recherche..."):
                res = rechercher_ville_monde(terme.strip())
                st.session_state["geo_results"] = res

        res = st.session_state.get("geo_results", [])
        if res:
            options = [
                f"{r.get('name')} — {r.get('admin1', '')} ({r.get('country', '')})"
                for r in res
            ]
            choix_idx = st.selectbox("Résultats trouvés :", range(len(options)), format_func=lambda i: options[i], key="geo_pick")
            if st.button("✅ Utiliser ce résultat", key="btn_geo_use"):
                r = res[choix_idx]
                st.session_state.position = {
                    "lat": float(r["latitude"]),
                    "lon": float(r["longitude"]),
                    "ville": f"{r.get('name')}, {r.get('country', '')}",
                    "pays": r.get("country", "?"),
                    "fuseau": r.get("timezone", "UTC")
                }
                donnees["position_actuelle"] = st.session_state.position
                sauvegarder_donnees(donnees)
                st.success(f"✅ {r.get('name')} appliquée")
                st.rerun()