import json
import random
import streamlit as st
import streamlit.components.v1 as components

# --- 1. OLDAL ÉS MEMÓRIA (SESSION STATE) ---
st.set_page_config(page_title="30. Zenei City Lego & Stúdió", page_icon="🎼", layout="wide")

if "music_xp" not in st.session_state:
    st.session_state.music_xp = 0
if "streak" not in st.session_state:
    st.session_state.streak = 0
if "quiz_note" not in st.session_state:
    st.session_state.quiz_note = "C4 (Középső C)"
if "quiz_clef" not in st.session_state:
    st.session_state.quiz_clef = "treble"
if "bad_idx" not in st.session_state:
    st.session_state.bad_idx = 2
if "composition" not in st.session_state:
    st.session_state.composition = [
        {"note": "C4 (Középső C)", "beats": 1},
        {"note": "E4 (1. vonal)", "beats": 1},
        {"note": "G4 (2. vonal)", "beats": 1},
        {"note": "C5 (3. köz)", "beats": 2},
    ]

def add_music_xp(pts: int) -> None:
    st.session_state.music_xp += pts

# --- 2. ZENEI ADATBANK (HANGOK, KULCSOK, HANGSZEREK, AKKORDOK) ---
TREBLE_NOTES = {
    "C4 (Középső C)": {"midi": 60, "pos": -2.0, "label": "C4"},
    "D4": {"midi": 62, "pos": -1.5, "label": "D4"},
    "E4 (1. vonal)": {"midi": 64, "pos": 0.0, "label": "E4"},
    "F4 (1. köz)": {"midi": 65, "pos": 0.5, "label": "F4"},
    "G4 (2. vonal)": {"midi": 67, "pos": 1.0, "label": "G4"},
    "A4 (2. köz)": {"midi": 69, "pos": 1.5, "label": "A4"},
    "H4 / B4 (3. vonal)": {"midi": 71, "pos": 2.0, "label": "H4"},
    "C5 (3. köz)": {"midi": 72, "pos": 2.5, "label": "C5"},
}

BASS_NOTES = {
    "C3 (2. köz)": {"midi": 48, "pos": 0.5, "label": "C3"},
    "D3 (3. vonal)": {"midi": 50, "pos": 1.0, "label": "D3"},
    "E3 (3. köz)": {"midi": 52, "pos": 1.5, "label": "E3"},
    "F3 (4. vonal)": {"midi": 53, "pos": 2.0, "label": "F3"},
    "G3 (4. köz)": {"midi": 55, "pos": 2.5, "label": "G3"},
    "A3 (5. vonal)": {"midi": 57, "pos": 3.0, "label": "A3"},
    "H3 / B3 (felső köz)": {"midi": 59, "pos": 3.5, "label": "H3"},
    "C4 (Középső C)": {"midi": 60, "pos": 4.0, "label": "C4"},
}

INSTRUMENTS = {
    "🎹 Zongora (Violinkulcs, nem transzponál)": {
        "clef": "treble", "transpose": 0, "wave": "triangle",
        "info": "A zongora jobb keze violinkulcsban olvas. Amit leírva látsz, pontosan az szól (0 félhang eltérés)."
    },
    "🎸 Gitár (Violinkulcs, 1 oktávval lejjebb szól)": {
        "clef": "treble", "transpose": -12, "wave": "triangle",
        "info": "A gitár kottáját violinkulcsban írják, de a valóságban 1 oktávval (-12 félhang) mélyebben szól."
    },
    "🎺 B-klarinét / Tenorszaxofon (B-hangolású)": {
        "clef": "treble", "transpose": -2, "wave": "sawtooth",
        "info": "Ha a B-klarinétos egy leírt C-t fúj, a zongorán valójában B (magyarul H) hang szól (-2 félhang)."
    },
    "🎻 Cselló / Basszusgitár (Basszuskulcs)": {
        "clef": "bass", "transpose": 0, "wave": "sine",
        "info": "A mély hangszerek basszuskulcsot (F-kulcsot) használnak, ahol a vonalak más hangnevet kapnak."
    },
}

CHORDS = {
    "C-dúr hármashangzat (C4 + E4 + G4)": [
        {"midi": 60, "pos": -2.0, "label": "C4"},
        {"midi": 64, "pos": 0.0, "label": "E4"},
        {"midi": 67, "pos": 1.0, "label": "G4"},
    ],
    "a-moll hármashangzat (A3 + C4 + E4)": [
        {"midi": 57, "pos": -3.0, "label": "A3"},
        {"midi": 60, "pos": -2.0, "label": "C4"},
        {"midi": 64, "pos": 0.0, "label": "E4"},
    ],
    "F-dúr hármashangzat (F4 + A4 + C5)": [
        {"midi": 65, "pos": 0.5, "label": "F4"},
        {"midi": 69, "pos": 1.5, "label": "A4"},
        {"midi": 72, "pos": 2.5, "label": "C5"},
    ],
    "G-dúr hármashangzat (G4 + H4 + D5)": [
        {"midi": 67, "pos": 1.0, "label": "G4"},
        {"midi": 71, "pos": 2.0, "label": "H4"},
        {"midi": 74, "pos": 3.0, "label": "D5"},
    ],
}

# --- 3. KOTTARAJZOLÓ ÉS HANGSZINTETIZÁTOR ---
def render_sheet_and_audio(notes_payload, clef="treble", wave="triangle", auto_id="player", simultaneous=False):
    data_json = json.dumps(notes_payload)
    sim_js = "true" if simultaneous else "false"
    html = f"""
    <div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:12px;padding:14px;color:#0f172a;">
      <div style="display:flex;gap:10px;align-items:center;margin-bottom:8px;">
        <button id="play_{auto_id}" style="background:#2563eb;color:white;border:none;padding:8px 16px;border-radius:8px;cursor:pointer;font-weight:600;">
          ▶️ Visszahallgatás
        </button>
        <span style="font-size:13px;color:#475569;">Kulcs: <b>{"Violinkulcs (G)" if clef=="treble" else "Basszuskulcs (F)"}</b> • Hangszín: <b>{wave}</b></span>
      </div>
      <svg id="svg_{auto_id}" width="100%" height="175" viewBox="0 0 760 175"></svg>
    </div>
    <script>
      (function() {{
        const notes = {data_json};
        const clef = "{clef}";
        const waveType = "{wave}";
        const simultaneous = {sim_js};
        const svg = document.getElementById("svg_{auto_id}");
        const btn = document.getElementById("play_{auto_id}");
        const NS = "http://w3.org";

        const lineY = list_y =;
        const baseBottomY = 105;
        const stepPx = 7.5;

        function el(tag, attrs) {{
          const node = document.createElementNS(NS, tag);
          for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
          return node;
        }}

        svg.innerHTML = "";
        lineY.forEach(y => {{
          svg.appendChild(el("line", {{ x1: 25, y1: y, x2: 735, y2: y, stroke: "#334155", "stroke-width": 1.5 }}));
        }});

        const clefText = el("text", {{
          x: 34, y: clef === "treble" ? 96 : 78,
          "font-size": "52", "font-family": "serif", fill: "#0f172a"
        }});
        clefText.textContent = clef === "treble" ? "𝄞" : "𝄢";
        svg.appendChild(clefText);

        let xCursor = 120;
        notes.forEach((n, idx) => {{
          const pos = typeof n.pos === "number" ? n.pos : 0;
          const beats = n.beats || 1;
          const cy = baseBottomY - (pos * 2 * stepPx);
          const drawX = simultaneous ? 150 : xCursor;

          if (pos <= -1.0) {{
            for (let p = -1.0; p >= pos; p -= 1.0) {{
              const ly = baseBottomY - (p * 2 * stepPx);
              svg.appendChild(el("line", {{ x1: drawX - 16, y1: ly, x2: drawX + 16, y2: ly, stroke: "#334155", "stroke-width": 1.5 }}));
            }}
          }}
          if (pos >= 5.0) {{
            for (let p = 5.0; p <= pos; p += 1.0) {{
              const ly = baseBottomY - (p * 2 * stepPx);
              svg.appendChild(el("line", {{ x1: drawX - 16, y1: ly, x2: drawX + 16, y2: ly, stroke: "#334155", "stroke-width": 1.5 }}));
            }}
          }}

          const isWhole = beats >= 4;
          const isHalf = beats >= 2 && beats < 4;

          svg.appendChild(el("ellipse", {{
            cx: drawX, cy: cy, rx: 10, ry: 7.2,
            fill: isWhole || isHalf ? "#ffffff" : "#0f172a",
            stroke: "#0f172a", "stroke-width": 2.2
          }}));

          if (!isWhole) {{
            const up = cy >= 75;
            const stemX = up ? drawX + 9.5 : drawX - 9.5;
            const stemY2 = up ? cy - 36 : cy + 36;
            svg.appendChild(el("line", {{ x1: stemX, y1: cy, x2: stemX, y2: stemY2, stroke: "#0f172a", "stroke-width": 2 }}));
          }}

          if (!simultaneous) {{
            const lbl = el("text", {{
              x: drawX, y: 150, "text-anchor": "middle",
              "font-size": "12", fill: "#334155", "font-family": "sans-serif"
            }});
            lbl.textContent = n.label || "";
            svg.appendChild(lbl);
            xCursor += 72;
          }}
        }});

        function midiToFreq(midi) {{
          return 440 * Math.pow(2, (midi - 69) / 12);
        }}

        btn.onclick = () => {{
          const AudioCtx = window.AudioContext || window.webkitAudioContext;
          const ctx = new AudioCtx();
          let t = ctx.currentTime + 0.05;
          const beatSec = 0.45;

          notes.forEach(n => {{
            const dur = Math.max(0.3, (n.beats || 1) * beatSec - 0.04);
            const osc = ctx.createOscillator();
            const gain = ctx.createGain();
            osc.type = waveType;
            osc.frequency.setValueAtTime(midiToFreq(n.midi), t);

            gain.gain.setValueAtTime(0.001, t);
            gain.gain.exponentialRampToValueAtTime(0.20, t + 0.02);
            gain.gain.exponentialRampToValueAtTime(0.001, t + dur);

            osc.connect(gain);
            gain.connect(ctx.destination);
            osc.start(t);
            osc.stop(t + dur + 0.02);
            if (!simultaneous) {{
              t += (n.beats || 1) * beatSec;
            }}
          }});
        }};
      }})();
    </script>
    """
    components.html(html, height=210)
# --- 4. KIRAKAT (HUD ÉS FÜLEK) ---
st.title("🎼 Zenei City Lego & Kotta-Stúdió (30. App)")
st.caption("Legós zeneelmélet, hangszerek és kulcsok, kotta-játékok és visszahallgatható zeneírás")

m1, m2, m3 = st.columns(3)
m1.metric("⭐ Zenei XP", f"{st.session_state.music_xp}")
m2.metric("🔥 Sorozat (Streak)", f"{st.session_state.streak}")
m3.metric("🎵 Mentett hangjegyek", f"{len(st.session_state.composition)} db")

st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "🧱 1. Zenei City Lego & Hangszerek",
    "🎯 2. Kotta-Kvíz",
    "🕵️ 3. Hamis Hang Vadász",
    "🎼 4. Zeneszerző Stúdió",
])

# ==============================================================================
# 1. FÜL: ZENEI CITY LEGO & HANGSZEREK
# ==============================================================================
with tab1:
    st.header("🧱 Zenei City Lego: Kockákból építjük a zenét")

    lego_mode = st.radio(
        "Válassz építőkockát:",
        [
            "1. Hangmagasság (C–H)",
            "2. Ritmus (Egész / Fél / Negyed)",
            "3. Akkordok (Egyszerre szóló hangok)",
            "4. Hangszerek & Kulcsok (Zongora, Gitár, Klarinét, Cselló)",
        ],
        horizontal=True,
    )

    if lego_mode.startswith("1."):
        clef_choice = st.selectbox("Kottakulcs:", ["Violinkulcs (G-kulcs)", "Basszuskulcs (F-kulcs)"])
        is_treble = clef_choice.startswith("Violinkulcs")
        palette = TREBLE_NOTES if is_treble else BASS_NOTES

        picked = st.selectbox("Válassz hangot:", list(palette.keys()))
        info = palette[picked]
        render_sheet_and_audio(
            [{"midi": info["midi"], "pos": info["pos"], "beats": 1, "label": info["label"]}],
            clef="treble" if is_treble else "bass",
            wave="triangle",
            auto_id="lego_pitch",
        )
        st.info("💡 **Kottaolvasási puska:** Violinkulcsban a vonalközök alulról felfelé: **F – A – C – E** (mint az angol *FACE* szó). A vonalak alulról felfelé: **E – G – H – D – F**.")

    elif lego_mode.startswith("2."):
        beat_choice = st.radio(
            "Ritmuskocka:",
            ["Negyed hang (1 ütem)", "Fél hang (2 ütem)", "Egész hang (4 ütem)"],
            horizontal=True,
        )
        beats_val = 1 if beat_choice.startswith("Negyed") else (2 if beat_choice.startswith("Fél") else 4)
        render_sheet_and_audio(
            [{"midi": 64, "pos": 0.0, "beats": beats_val, "label": f"{beats_val} ütem"}],
            clef="treble",
            wave="triangle",
            auto_id="lego_rhythm",
        )
        st.info("💡 **Ritmus-Lego:** A negyed hang teli fejű + száras (1 ütem), a fél hang üres fejű + száras (2 ütem), az egész hang üres fejű szár nélkül (4 ütem).")

    elif lego_mode.startswith("3."):
        chord_name = st.selectbox("Válassz akkordot:", list(CHORDS.keys()))
        chord_notes = CHORDS[chord_name]
        payload = [{"midi": n["midi"], "pos": n["pos"], "beats": 2, "label": n["label"]} for n in chord_notes]
        render_sheet_and_audio(
            payload,
            clef="treble",
            wave="triangle",
            auto_id="lego_chord",
            simultaneous=True,
        )
        st.info("💡 **Akkord-Lego:** A hármashangzat 3 hangból áll, amelyek egymás felett ülnek a kottán és egyszerre szólalnak meg.")

    else:
        inst_name = st.selectbox("Válassz hangszert:", list(INSTRUMENTS.keys()))
        inst = INSTRUMENTS[inst_name]
        written_midi = 60  # Leírt C4
        sounding_midi = written_midi + inst["transpose"]
        render_sheet_and_audio(
            [{"midi": sounding_midi, "pos": -2.0 if inst["clef"] == "treble" else 4.0, "beats": 2, "label": "Leírt C"}],
            clef=inst["clef"],
            wave=inst["wave"],
            auto_id="lego_inst",
        )
        st.info(f"🎼 **Hangszer-magyarázat:** {inst['info']}")

    if st.button("✅ Megértettem ezt a kockát (+10 XP)"):
        add_music_xp(10)
        st.toast("+10 Zenei XP jóváírva!")

# ==============================================================================
# 2. FÜL: KOTTA-KVÍZ (VIZUÁLIS & HALLÁS UTÁNI FELISMERÉS)
# ==============================================================================
with tab2:
    st.header("🎯 Kotta-Kvíz: Melyik hangot látod és hallod?")

    q_col1, q_col2 = st.columns([3, 1])
    with q_col2:
        quiz_mode = st.selectbox("Kvíz mód:", ["Violinkulcs", "Basszuskulcs"])
        target_clef = "treble" if quiz_mode == "Violinkulcs" else "bass"
        if target_clef != st.session_state.quiz_clef:
            st.session_state.quiz_clef = target_clef
            pool = list(TREBLE_NOTES.keys()) if target_clef == "treble" else list(BASS_NOTES.keys())
            st.session_state.quiz_note = random.choice(pool)
            st.rerun()

        if st.button("🎲 Új hang sorsolása"):
            pool = list(TREBLE_NOTES.keys()) if target_clef == "treble" else list(BASS_NOTES.keys())
            st.session_state.quiz_note = random.choice(pool)
            st.rerun()

    note_dict = TREBLE_NOTES if st.session_state.quiz_clef == "treble" else BASS_NOTES
    if st.session_state.quiz_note not in note_dict:
        st.session_state.quiz_note = list(note_dict.keys())[0]

    curr_info = note_dict[st.session_state.quiz_note]
    with q_col1:
        render_sheet_and_audio(
            [{"midi": curr_info["midi"], "pos": curr_info["pos"], "beats": 1, "label": "?"}],
            clef=st.session_state.quiz_clef,
            wave="triangle",
            auto_id="quiz_player",
        )

    guess = st.radio("Válaszd ki a hang nevét:", list(note_dict.keys()), horizontal=True, key="quiz_guess")
    if st.button("✔️ Válasz ellenőrzése"):
        if guess == st.session_state.quiz_note:
            st.session_state.streak += 1
            add_music_xp(20)
            st.success(f"🎉 **Találat!** Ez valóban a **{st.session_state.quiz_note}**! (+20 XP)")
            st.session_state.quiz_note = random.choice(list(note_dict.keys()))
            st.rerun()
        else:
            st.session_state.streak = 0
            st.error(f"❌ Nem egészen! A helyes válasz: **{st.session_state.quiz_note}**. Hallgasd meg még egyszer!")
# ==============================================================================
# 3. FÜL: HAMIS HANG VADÁSZ (ZENEI HIBAKERESÉS)
# ==============================================================================
with tab3:
    st.header("🕵️ Hamis Hang Vadász: Keresd meg az elrontott hangot!")
    st.write("Hallgasd meg a *Boci, boci tarka* első 4 hangját (`C4 - E4 - C4 - E4`), de vigyázat: **az egyik hang hamis**!")

    if st.button("🎲 Új hamis dallam generálása"):
        st.session_state.bad_idx = random.choice([0, 1, 2, 3])
        st.rerun()

    clean_melody = [
        {"midi": 60, "pos": -2.0, "beats": 1, "label": "1. hang"},
        {"midi": 64, "pos": 0.0, "beats": 1, "label": "2. hang"},
        {"midi": 60, "pos": -2.0, "beats": 1, "label": "3. hang"},
        {"midi": 64, "pos": 0.0, "beats": 1, "label": "4. hang"},
    ]

    buggy_melody = []
    for i, item in enumerate(clean_melody):
        copy_item = dict(item)
        if i == st.session_state.bad_idx:
            # Elrontjuk a hangot (+3 félhanggal eltoljuk)
            copy_item["midi"] += 3
            copy_item["pos"] += 1.5
        buggy_melody.append(copy_item)

    render_sheet_and_audio(buggy_melody, clef="treble", wave="triangle", auto_id="detective_player")

    suspect = st.radio(
        "Hanyadik hang ugrott el hamis irányba?",
        ["1. hang", "2. hang", "3. hang", "4. hang"],
        horizontal=True,
    )

    if st.button("🔎 Hamis hang leleplezése"):
        chosen_idx = int(suspect[0]) - 1
        if chosen_idx == st.session_state.bad_idx:
            st.balloons()
            st.success(f"🎯 **Zseniális hallás és kottaolvasás!** Valóban a **{suspect}** csúszott el! (+30 XP)")
            add_music_xp(30)
            st.session_state.bad_idx = random.choice([0, 1, 2, 3])
        else:
            st.error("❌ Ez a hang a helyén volt! Kattints újra a **▶️ Visszahallgatás** gombra, és figyeld a kottát!")

# ==============================================================================
# 4. FÜL: ZENESZERZŐ STÚDIÓ (ZENEÍRÁS & VISSZAHALLGATÁS)
# ==============================================================================
with tab4:
    st.header("🎼 Zeneszerző Stúdió: Építs saját dallamot Legóból!")
    st.write("Rakj egymás mellé hang- és ritmuskockákat, válassz hangszert, és hallgasd vissza a saját szerzeményedet!")

    s_col1, s_col2, s_col3, s_col4 = st.columns([2, 2, 1, 1])
    with s_col1:
        new_note = st.selectbox("Új hangjegy:", list(TREBLE_NOTES.keys()), key="studio_note")
    with s_col2:
        new_beat_label = st.selectbox("Ritmus (hossz):", ["Negyed (1 ütem)", "Fél (2 ütem)", "Egész (4 ütem)"])
        new_beats = 1 if new_beat_label.startswith("Negyed") else (2 if new_beat_label.startswith("Fél") else 4)
    with s_col3:
        st.write("")
        st.write("")
        if st.button("➕ Kocka hozzáadása"):
            if len(st.session_state.composition) < 8:
                st.session_state.composition.append({"note": new_note, "beats": new_beats})
                add_music_xp(5)
                st.rerun()
            else:
                st.warning("Maximum 8 hang fér ki egyszerre a kottára!")
    with s_col4:
        st.write("")
        st.write("")
        if st.button("🗑️ Kotta törlése"):
            st.session_state.composition = []
            st.rerun()

    studio_inst_name = st.selectbox("Milyen hangszeren szólaljon meg a műved?", list(INSTRUMENTS.keys()), key="studio_inst")
    studio_inst = INSTRUMENTS[studio_inst_name]

    if st.session_state.composition:
        comp_payload = []
        for item in st.session_state.composition:
            n_info = TREBLE_NOTES[item["note"]]
            comp_payload.append({
                "midi": n_info["midi"] + studio_inst["transpose"],
                "pos": n_info["pos"],
                "beats": item["beats"],
                "label": f"{n_info['label']} ({item['beats']}ü)",
            })

        render_sheet_and_audio(
            comp_payload,
            clef="treble",
            wave=studio_inst["wave"],
            auto_id="studio_player",
        )
        st.success("🎧 Kattints a kotta feletti **▶️ Visszahallgatás** gombra, hogy meghallgasd a szerzeményedet!")
    else:
        st.info("A kottád jelenleg üres. Adj hozzá hangjegyeket a fenti **➕ Kocka hozzáadása** gombbal!")
