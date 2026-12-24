import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime

from storage import charger_donnees, sauvegarder_donnees
from api_aladhan import (recuperer_mouaqit_coords, recuperer_mouaqit_ville,
                          recuperer_qibla_coords, convertir_gToH)
from api_quran import rechercher, get_surah, audio_ayah
from api_extras import get_asma_alhusna, ADHKAR
from api_mosque import trouver_mosquees_proches
from logique import (prochaine_priere, format_duree, detecter_position,
                     jours_blancs, get_manasikat_avec_cache)
from location_selector import render_location_selector

st.set_page_config(page_title="Al-Hidaya", page_icon="🕌", layout="wide")

@st.cache_data(ttl=600)
def get_mouaqit_cached(lat, lon):
    return recuperer_mouaqit_coords(round(lat, 4), round(lon, 4))

@st.cache_data(ttl=600)
def get_qibla_cached(lat, lon):
    return recuperer_qibla_coords(round(lat, 4), round(lon, 4))

@st.cache_data(ttl=600)
def get_hijri_cached():
    return convertir_gToH()

if "donnees" not in st.session_state:
    st.session_state.donnees = charger_donnees()
if "position" not in st.session_state:
    st.session_state.position = st.session_state.donnees.get("position_actuelle")
if "notif_vues" not in st.session_state:
    st.session_state.notif_vues = set()

donnees = st.session_state.donnees

# ===== GPS via query params (téléphone) =====
qp = st.query_params
if "lat" in qp and "lon" in qp:
    try:
        new_lat = float(qp["lat"])
        new_lon = float(qp["lon"])
        new_ville = qp.get("ville", "Ma position GPS")
        if (not st.session_state.position or
            abs(st.session_state.position.get("lat", 0) - new_lat) > 0.0001 or
            abs(st.session_state.position.get("lon", 0) - new_lon) > 0.0001):
            st.session_state.position = {
                "lat": new_lat, "lon": new_lon,
                "ville": new_ville, "pays": "GPS", "fuseau": "Local"
            }
            donnees["position_actuelle"] = st.session_state.position
            sauvegarder_donnees(donnees)
            st.query_params.clear()
            st.rerun()
    except Exception:
        pass

st.title("🕌 Al-Hidaya — Application Islamique")
st.caption("Horaires · Qibla · Hégire · Coran · Mosquées proches · Mondial")

# ===== SIDEBAR =====
with st.sidebar:
    st.header("📍 Ma position")

    if st.button("📍 Détecter automatiquement (IP)", use_container_width=True):
        with st.spinner("Détection en cours..."):
            pos = detecter_position()
            if pos:
                st.session_state.position = pos
                donnees["position_actuelle"] = pos
                sauvegarder_donnees(donnees)
                st.success(f"✅ {pos['ville']}, {pos['pays']}")
                st.rerun()
            else:
                st.error("❌ Impossible. Choisissez manuellement.")

    st.divider()
    render_location_selector(donnees, sauvegarder_donnees)

    if st.session_state.position:
        p = st.session_state.position
        st.info(f"📍 **{p.get('ville','?')}**\n\n`{p['lat']:.4f}, {p['lon']:.4f}`")

    st.divider()
    st.header("🔔 Rappels")
    n = donnees["notifications"]
    n["actif"] = st.checkbox("Activer les rappels", value=n["actif"])
    n["delai_minutes"] = st.slider("Minutes avant l'adhan", 0, 60, n["delai_minutes"], 5)
    if st.button("💾 Sauvegarder"):
        sauvegarder_donnees(donnees)
        st.toast("✅ Sauvegardé")

# ===== FRAGMENT COUNTDOWN + NOTIFICATIONS =====
@st.fragment(run_every="1s")
def bloc_countdown(prieres):
    nom, t = prochaine_priere(prieres)
    duree = format_duree(t - datetime.now())
    st.markdown(f"### ⏳ Prochaine prière : **{nom}** à **{t.strftime('%H:%M')}** — dans **{duree}**")

    donnees_local = st.session_state.donnees
    notif = donnees_local["notifications"]
    if notif["actif"]:
        restant = (t - datetime.now()).total_seconds()
        if 0 <= restant <= notif["delai_minutes"] * 60:
            cle = f"{t.strftime('%Y-%m-%d_%H:%M')}_{nom}"
            if cle not in st.session_state.notif_vues:
                st.toast(f"🕌 Rappel : {nom} dans {int(restant // 60)} min", icon="🔔")
                st.balloons()
                st.session_state.notif_vues.add(cle)

# ===== TABS =====
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🕌 Prières", "🌍 Monde", "🧭 Qibla", "📅 Hégire",
    "🕌 Mosquées", "📖 Coran", "☪️ Extras"
])

# ===== TAB 1 : PRIÈRES =====
# ===== TAB 1 : PRIÈRES =====
with tab1:
    if not st.session_state.position:
        st.warning("⚠️ Choisissez une localisation dans la barre latérale.")
    else:
        p = st.session_state.position
        st.caption(f"📍 Localisation : **{p.get('ville', '?')}** ({p['lat']:.4f}, {p['lon']:.4f})")

        with st.spinner("Chargement des horaires..."):
            data = get_mouaqit_cached(p["lat"], p["lon"])

        if data is None:
            st.error("❌ Impossible de récupérer les horaires. Vérifiez votre connexion Internet.")
        else:
            data["ville"] = p.get("ville", data.get("ville", "?"))
            st.subheader(f"🕌 {data['ville']} — {data['date_hijri']}")
            st.caption(f"📅 {data['date_greg']} · 🌍 {data['fuseau']}")

            bloc_countdown(data["prieres"])

            prieres_ordre = [
                ("Fajr", "🌙", "Aube"),
                ("Lever", "🌅", "Lever du soleil"),
                ("Dhuhr", "☀️", "Midi"),
                ("Asr", "🌤️", "Après-midi"),
                ("Maghrib", "🌆", "Coucher"),
                ("Isha", "🌃", "Nuit"),
            ]

            st.markdown("### 🕌 Horaires de la journée")
            for nom_p, emoji, desc in prieres_ordre:
                heure = data["prieres"].get(nom_p, data["prieres"].get("Sunrise", "?"))
                st.markdown(
                    f"""
                    <div style="display:flex; justify-content:space-between; align-items:center;
                                padding:12px 16px; margin:6px 0; border-radius:10px;
                                background:#1e2a38; border-left:4px solid #f5b041;">
                      <div style="font-size:18px; font-weight:bold; color:#f5b041;">
                        {emoji} {nom_p}
                      </div>
                      <div style="font-size:16px; color:#bbb;">{desc}</div>
                      <div style="font-size:22px; font-weight:bold; color:#2ecc71;">
                        {heure}
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        

# ===== TAB 2 : MONDE =====
with tab2:
    st.subheader("🌍 Comparer les horaires de prière entre plusieurs villes")
    villes_input = st.text_area(
        "Villes (format: Ville, Pays)",
        value="Tunis, Tunisia\nKairouan, Tunisia\nParis, France\nMakkah, Saudi Arabia\nLondon, UK",
        height=130,
        key="monde_input"
    )

    if st.button("🔍 Comparer", key="btn_comparer"):
        villes = [line.strip() for line in villes_input.split("\n") if line.strip()]
        resultats = []
        erreurs = []
        if villes:
            with st.spinner(f"Chargement de {len(villes)} villes..."):
                for v in villes:
                    if "," in v:
                        nom_v, pays_v = [x.strip() for x in v.split(",", 1)]
                    else:
                        nom_v, pays_v = v, ""
                    d = recuperer_mouaqit_ville(nom_v, pays_v) if pays_v else recuperer_mouaqit_ville(nom_v)
                    if d:
                        resultats.append(d)
                    else:
                        erreurs.append(v)
        st.session_state["monde_resultats"] = resultats
        st.session_state["monde_erreurs"] = erreurs

    resultats = st.session_state.get("monde_resultats", [])
    erreurs = st.session_state.get("monde_erreurs", [])

    if erreurs:
        st.warning(f"⚠️ Impossible de charger : {', '.join(erreurs)}")

    if resultats:
        st.success(f"✅ {len(resultats)} ville(s) chargée(s)")
        for d in resultats:
            with st.expander(f"📍 {d['ville']}, {d['pays']} — {d['date_hijri']}", expanded=True):
                c = st.columns(6)
                for i, nom_p in enumerate(["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"]):
                    c[i].metric(nom_p, d["prieres"][nom_p])

        tableau = [
            {"Ville": f"{d['ville']}, {d['pays']}",
             **{k: d["prieres"][k] for k in ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]}}
            for d in resultats
        ]
        st.dataframe(tableau, use_container_width=True)
# ===== TAB 3 : QIBLA =====
with tab3:
    st.subheader("🧭 Direction de la Qibla (Boussole en temps réel)")
    p = st.session_state.position
    lat_init = p["lat"] if p else 35.6120
    lon_init = p["lon"] if p else 10.0550
    nom_init = p.get("ville", "Reqada") if p else "Reqada"

    data_q = get_qibla_cached(lat_init, lon_init)
    angle_init = data_q["direction"] if data_q else 112.0

    st.info(f"📍 Position actuelle : **{nom_init}** (`{lat_init:.4f}, {lon_init:.4f}`) → Qibla : **{angle_init}°**")

    compass_html = f"""
    <!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
      body {{ font-family: Arial, sans-serif; background: transparent; color: #eee; text-align: center; margin: 0; padding: 10px; }}
      .wrap {{ display: flex; flex-direction: column; align-items: center; }}
      canvas {{ background: #16222f; border-radius: 50%; border: 3px solid #f5b041; margin: 10px 0; max-width: 90vw; height: auto; }}
      .btn {{ border: none; padding: 12px 18px; border-radius: 8px; font-weight: bold; font-size: 15px; margin: 6px; cursor: pointer; }}
      .btn-blue {{ background: #3498db; color: white; }}
      .btn-green {{ background: #2ecc71; color: #111; }}
      .info {{ font-size: 16px; margin: 8px 0; }}
      .big {{ font-size: 26px; font-weight: bold; color: #2ecc71; }}
      .hint {{ font-size: 13px; color: #bbb; max-width: 420px; }}
    </style></head><body>
    <div class="wrap">
      <canvas id="compass" width="300" height="300"></canvas>
      <div class="big" id="angleText">Qibla : {angle_init:.1f}°</div>
      <div class="info" id="headingText">Cap du téléphone : --°</div>
      <div class="info" id="gpsText">GPS : {lat_init:.4f}, {lon_init:.4f}</div>
      <div>
        <button class="btn btn-blue" onclick="demarrerBoussole()">🧭 Activer la boussole</button>
        <button class="btn btn-green" onclick="obtenirGPS()">📍 GPS exact + Appliquer</button>
      </div>
      <div class="hint" id="status">Sur téléphone (HTTPS), activez la boussole et le GPS.</div>
    </div>
    <script>
      let qibla = {angle_init}, heading = 0, listening = false;
      function qiblaAngle(lat, lon) {{
        const kLat = 21.4225*Math.PI/180, kLon = 39.8262*Math.PI/180;
        const p1 = lat*Math.PI/180, dLon = kLon - lon*Math.PI/180;
        const y = Math.sin(dLon)*Math.cos(kLat), x = Math.cos(p1)*Math.sin(kLat) - Math.sin(p1)*Math.cos(kLat)*Math.cos(dLon);
        let a = Math.atan2(y, x)*180/Math.PI; if (a < 0) a += 360; return a;
      }}
      function dessiner() {{
        const c = document.getElementById('compass'), ctx = c.getContext('2d');
        const cx = 150, cy = 150, r = 130; ctx.clearRect(0,0,300,300);
        ctx.beginPath(); ctx.arc(cx,cy,r,0,2*Math.PI); ctx.fillStyle='#16222f'; ctx.fill(); ctx.lineWidth=3; ctx.strokeStyle='#f5b041'; ctx.stroke();
        for (let i=0;i<360;i+=15) {{
          const rad=(i-90)*Math.PI/180, len=(i%90===0)?18:8;
          ctx.beginPath(); ctx.moveTo(cx+Math.cos(rad)*(r-4),cy+Math.sin(rad)*(r-4)); ctx.lineTo(cx+Math.cos(rad)*(r-4-len),cy+Math.sin(rad)*(r-4-len));
          ctx.strokeStyle=(i%90===0)?'#f5b041':'#556677'; ctx.lineWidth=(i%90===0)?3:1; ctx.stroke();
        }}
        ctx.font='bold 18px Arial'; ctx.textAlign='center'; ctx.textBaseline='middle';
        [['N',0,'#f5b041'],['E',90,'#ddd'],['S',180,'#ddd'],['O',270,'#ddd']].forEach(([t,a,col])=>{{
          const rad=(a-90)*Math.PI/180; ctx.fillStyle=col; ctx.fillText(t, cx+Math.cos(rad)*(r-32), cy+Math.sin(rad)*(r-32));
        }});
        const radN=((qibla-heading)-90)*Math.PI/180, nx=cx+Math.cos(radN)*(r-35), ny=cy+Math.sin(radN)*(r-35);
        ctx.beginPath(); ctx.moveTo(cx,cy); ctx.lineTo(nx,ny); ctx.strokeStyle='#2ecc71'; ctx.lineWidth=6; ctx.stroke();
        ctx.beginPath(); ctx.arc(nx,ny,10,0,2*Math.PI); ctx.fillStyle='#2ecc71'; ctx.fill();
        ctx.font='22px Arial'; ctx.fillText('🕋', cx, cy);
        ctx.beginPath(); ctx.arc(cx, cy-r+10, 6, 0, 2*Math.PI); ctx.fillStyle='#f5b041'; ctx.fill();
      }}
      function updateUI() {{
        document.getElementById('angleText').innerText='Qibla : '+qibla.toFixed(1)+'°';
        document.getElementById('headingText').innerText=listening?('Cap : '+Math.round(heading)+'°'):'Cap : --°';
        dessiner();
      }}
      async function demarrerBoussole() {{
        const s=document.getElementById('status');
        try {{
          if (typeof DeviceOrientationEvent!=='undefined' && typeof DeviceOrientationEvent.requestPermission==='function') {{
            const perm=await DeviceOrientationEvent.requestPermission(); if (perm!=='granted') {{ s.innerText='❌ Permission refusée.'; return; }}
          }}
          window.addEventListener('deviceorientationabsolute', onOrient, true);
          window.addEventListener('deviceorientation', onOrient, true);
          listening=true; s.innerText='✅ Boussole activée.'; updateUI();
        }} catch(e) {{ s.innerText='⚠️ '+e.message; }}
      }}
      function onOrient(ev) {{
        let h=null;
        if (typeof ev.webkitCompassHeading==='number' && !isNaN(ev.webkitCompassHeading)) h=ev.webkitCompassHeading;
        else if (ev.alpha!==null) h=360-ev.alpha;
        if (h!==null) {{ heading=h; updateUI(); }}
      }}
      function obtenirGPS() {{
        const s=document.getElementById('status');
        if (!navigator.geolocation) {{ s.innerText='❌ GPS non supporté.'; return; }}
        s.innerText='⏳ Recherche GPS...';
        navigator.geolocation.getCurrentPosition((pos)=>{{
          const lat=pos.coords.latitude, lon=pos.coords.longitude; qibla=qiblaAngle(lat,lon);
          document.getElementById('gpsText').innerText='GPS : '+lat.toFixed(4)+', '+lon.toFixed(4);
          s.innerText='✅ GPS obtenu. Envoi...'; updateUI();
          const u=new URL(window.top.location.href);
          u.searchParams.set('lat',lat.toFixed(6)); u.searchParams.set('lon',lon.toFixed(6)); u.searchParams.set('ville','Ma position GPS');
          window.top.location.href=u.toString();
        }}, (err)=>{{ s.innerText='❌ GPS refusé : '+err.message; }}, {{ enableHighAccuracy:true, timeout:15000, maximumAge:0 }});
      }}
      dessiner();
    </script></body></html>
    """
    components.html(compass_html, height=520, scrolling=False)

# ===== TAB 4 : HÉGIRE =====
with tab4:
    st.subheader("📅 Date Hégirienne & Occasions")
    col1, col2 = st.columns(2)

    with col1:
        if st.button("🗓️ Date hégirienne d'aujourd'hui", key="btn_hijri"):
            st.session_state["hijri_res"] = get_hijri_cached()

    with col2:
        if st.button("📿 Charger les occasions", key="btn_manasikat"):
            with st.spinner("Calcul..."):
                st.session_state["manasikat_res"] = get_manasikat_avec_cache(donnees, force_refresh=True)
                sauvegarder_donnees(donnees)

    if st.session_state.get("hijri_res"):
        h = st.session_state["hijri_res"]
        st.success(f"**Grégorien** : {h['greg']} — **Hégirien** : {h['hijri']} ({h['hijri_ar']})")

    if st.session_state.get("manasikat_res"):
        liste = st.session_state["manasikat_res"]
        st.dataframe(
            [{"Occasion": o["nom"], "Date": o["date"], "Jours restants": o["jours"]} for o in liste],
            use_container_width=True
        )

    st.divider()
    st.subheader("🌕 Jours Blancs (Ayyam al-Bid)")
    if st.button("🌕 Calculer les prochains jours blancs", key="btn_blancs"):
        with st.spinner("Calcul..."):
            st.session_state["blancs_res"] = jours_blancs(donnees)

    for b in st.session_state.get("blancs_res", []):
        if b["jours"] == 0:
            st.success(f"⭐ **{b['nom']}** — **AUJOURD'HUI** ({b['date']})")
        else:
            st.info(f"🌕 **{b['nom']}** — dans **{b['jours']}** jour(s) · {b['date']} ({b['hijri']})")

# ===== TAB 5 : MOSQUÉES (AMÉLIORÉ) =====
with tab5:
    st.subheader("🕌 Mosquées proches de vous")
    if not st.session_state.position:
        st.warning("⚠️ Choisissez une position d'abord.")
    else:
        p = st.session_state.position
        st.caption(f"📍 Autour de **{p.get('ville','?')}** ({p['lat']:.4f}, {p['lon']:.4f})")

        rayon = st.slider("Rayon de recherche (mètres)", 500, 20000, 5000, 500, key="mosq_rayon_slider")

        if st.button("🔍 Chercher les mosquées proches", key="btn_mosq"):
            with st.spinner(f"Recherche dans {rayon}m (peut prendre 5-15s)..."):
                res = trouver_mosquees_proches(p["lat"], p["lon"], rayon)
                st.session_state["mosq_res"] = res
                st.session_state["mosq_rayon"] = rayon

        mosq = st.session_state.get("mosq_res", [])
        if mosq:
            st.success(f"✅ {len(mosq)} mosquée(s) trouvée(s) dans un rayon de {st.session_state.get('mosq_rayon', 5000)}m")
            for i, m in enumerate(mosq[:30], 1):
                dist = f"{m['distance_m']} m" if m["distance_m"] < 1000 else f"{m['distance_m']/1000:.2f} km"
                emoji = "🥇" if i == 1 else ("🥈" if i == 2 else ("🥉" if i == 3 else "🕌"))
                with st.expander(f"{emoji} #{i} — **{m['nom']}** ({dist})", expanded=(i == 1)):
                    st.write(f"📍 Distance : **{dist}** · `{m['lat']:.5f}, {m['lon']:.5f}`")
                    if m.get("adresse"):
                        st.write(f"🏠 {m['adresse']}")
                    if m.get("telephone"):
                        st.write(f"📞 {m['telephone']}")
                    if m.get("site"):
                        st.write(f"🌐 {m['site']}")
                    st.markdown(f"[🗺️ Ouvrir dans Google Maps](https://www.google.com/maps?q={m['lat']},{m['lon']})")
        elif "mosq_res" in st.session_state:
            st.warning(
                f"⚠️ Aucune mosquée trouvée dans un rayon de {st.session_state.get('mosq_rayon', 5000)}m "
                f"autour de **{p.get('ville', '?')}**.\n\n"
                "💡 Conseils :\n"
                "- Essayez un rayon plus grand (5000m à 10000m).\n"
                "- Vérifiez votre position dans la barre latérale (ex: Kairouan ville pour plus de résultats).\n"
                "- L'API OpenStreetMap peut être temporairement lente ; réessayez dans quelques secondes."
            )

# ===== TAB 6 : CORAN =====
with tab6:
    st.subheader("📖 Recherche dans le Coran")
    col_a, col_b = st.columns([3, 1])
    with col_a:
        terme = st.text_input("Mot-clé en arabe (ex: الصبر, الرحمن, يوسف)", key="coran_terme")
    with col_b:
        st.write("")
        st.write("")
        btn_recherche = st.button("🔍 Rechercher", use_container_width=True, key="btn_quran_search")

    if btn_recherche and terme:
        with st.spinner("Recherche..."):
            st.session_state["coran_res"] = rechercher(terme)

    res = st.session_state.get("coran_res", [])
    if res:
        st.success(f"✅ {len(res)} résultat(s)")
        for r in res:
            with st.expander(f"📖 {r['surah_name']} ({r['surah_en']}) — Sourate {r['surah']}, verset {r['ayah']}"):
                st.markdown(f"**{r['text']}**")
                st.audio(audio_ayah(r["surah"], r["ayah"]))
    elif "coran_res" in st.session_state:
        st.warning("Aucun résultat (ou API AlQuran inaccessible). Vérifiez le terminal.")

    st.divider()
    st.subheader("📚 Lire une sourate complète")
    num = st.number_input("Numéro de sourate (1-114)", min_value=1, max_value=114, value=1, key="coran_num")

    if st.button("📖 Charger la sourate", key="btn_surah"):
        with st.spinner("Chargement..."):
            st.session_state["surah_res"] = get_surah(int(num))

    s = st.session_state.get("surah_res")
    if s:
        st.success(f"**{s['nom']}** ({s['nom_en']}) — {s['nb_ayahs']} versets")
        st.markdown("\n\n".join([f"**[{a['num']}]** {a['text']}" for a in s["ayahs"]]))
        st.divider()
        num_ayah = st.selectbox("🎧 Écouter un verset (audio)", [a["num"] for a in s["ayahs"]], key="ayah_audio")
        st.audio(audio_ayah(s["numero"], num_ayah))

# ===== TAB 7 : EXTRAS =====
with tab7:
    st.subheader("☪️ Extras")
    sub1, sub2, sub3 = st.tabs(["99 Noms d'Allah", "Adhkar", "📿 Tasbih"])

    with sub1:
        if st.button("📿 Charger les 99 noms", key="btn_asma"):
            with st.spinner("Chargement..."):
                st.session_state["asma_res"] = get_asma_alhusna()
        asma = st.session_state.get("asma_res", [])
        if asma:
            st.dataframe(asma, use_container_width=True)
        elif "asma_res" in st.session_state:
            st.warning("Impossible de charger les 99 noms (API inaccessible).")

    with sub2:
        cat = st.selectbox("Catégorie", list(ADHKAR.keys()))
        for i, a in enumerate(ADHKAR[cat], 1):
            st.markdown(f"### {i}. {a['texte']}")
            st.caption(f"🔁 {a['repetition']} fois · 📚 {a['source']}")

    with sub3:
        if "tasbih" not in st.session_state:
            st.session_state.tasbih = 0
        c1, c2, c3 = st.columns(3)
        c1.metric("Compteur", st.session_state.tasbih)
        if c2.button("➕ +1 (Subhan Allah)", use_container_width=True):
            st.session_state.tasbih += 1
            st.rerun()
        if c3.button("🔄 Réinitialiser", use_container_width=True):
            st.session_state.tasbih = 0
            st.rerun()