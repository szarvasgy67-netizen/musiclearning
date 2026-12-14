import json
import streamlit as st
import streamlit.components.v1 as components
from piano_db import PIANO_PIECES
from midi_loader import parse_midi_bytes


st.set_page_config(page_title="Interaktív Kottarajzoló & Zongora Labor", page_icon="🎼", layout="wide")

# --- HANGTÉRKÉP (MIDI + KOTTAVONAL POZÍCIÓ) ---
NOTE_SPECS = {
    "C3": {"midi": 48, "pos": -5.5}, "C#3": {"midi": 49, "pos": -5.5},
    "D3": {"midi": 50, "pos": -5.0}, "Eb3": {"midi": 51, "pos": -4.5},
    "E3": {"midi": 52, "pos": -4.5}, "F3": {"midi": 53, "pos": -4.0},
    "F#3": {"midi": 54, "pos": -4.0}, "G3": {"midi": 55, "pos": -3.5},
    "G#3": {"midi": 56, "pos": -3.5}, "A3": {"midi": 57, "pos": -3.0},
    "Bb3": {"midi": 58, "pos": -2.5}, "H3": {"midi": 59, "pos": -2.5},
    "C4": {"midi": 60, "pos": -2.0}, "C#4": {"midi": 61, "pos": -2.0},
    "D4": {"midi": 62, "pos": -1.5}, "D#4": {"midi": 63, "pos": -1.5},
    "Eb4": {"midi": 63, "pos": -1.0}, "E4": {"midi": 64, "pos": 0.0},
    "F4": {"midi": 65, "pos": 0.5}, "F#4": {"midi": 66, "pos": 0.5},
    "G4": {"midi": 67, "pos": 1.0}, "G#4": {"midi": 68, "pos": 1.0},
    "A4": {"midi": 69, "pos": 1.5}, "A#4": {"midi": 70, "pos": 1.5},
    "Bb4": {"midi": 70, "pos": 2.0}, "H4": {"midi": 71, "pos": 2.0},
    "C5": {"midi": 72, "pos": 2.5}, "C#5": {"midi": 73, "pos": 2.5},
    "D5": {"midi": 74, "pos": 3.0}, "D#5": {"midi": 75, "pos": 3.0},
    "Eb5": {"midi": 75, "pos": 3.5}, "E5": {"midi": 76, "pos": 3.5},
    "F5": {"midi": 77, "pos": 4.0}, "F#5": {"midi": 78, "pos": 4.0},
    "G5": {"midi": 79, "pos": 4.5}, "G#5": {"midi": 80, "pos": 4.5},
    "A5": {"midi": 81, "pos": 5.0}, "H5": {"midi": 83, "pos": 5.5},
    "C6": {"midi": 84, "pos": 6.0}, "C#6": {"midi": 85, "pos": 6.0},
    "D#6": {"midi": 87, "pos": 6.5},
}

ALL_NOTE_NAMES = list(NOTE_SPECS.keys())

st.title("🎼 Interaktív Kottarajzoló & Akusztikus Zongora Labor")
st.caption("Kattintós kottarajzoló élő kurzorral • Beépített akusztikus zongoramotor • 50 klasszikus zongoramű")

tab1, tab2 = st.tabs([
    "✏️ 1. Kattintós Kottarajzoló (Élő kurzorral)",
    "🎹 2. Zongora Remix & Kísérletező Labor (50 mű)",
])

# ==============================================================================
# 1. FÜL: KATTINTÓS KOTTARAJZOLÓ AKUSZTIKUS ZONGORAHANGGAL
# ==============================================================================
with tab1:
    st.header("✏️ Rajzolj a kottára – élőben látod és hallod, melyik hangnál jársz!")

    c1, c2, c3 = st.columns(3)
    with c1:
        clef_choice = st.selectbox("Kottakulcs:", ["Violinkulcs (G-kulcs)", "Basszuskulcs (F-kulcs)"])
    with c2:
        rhythm_choice = st.selectbox(
            "Ritmuskocka:",
            ["Negyed (1 ütem)", "Fél (2 ütem)", "Egész (4 ütem)", "Nyolcad (0.5 ütem)", "Triola (0.33 ütem)"]
        )
    with c3:
        wave_choice = st.selectbox(
            "Hangszer hangja:",
            ["🎹 Akusztikus Zongora", "🎻 Vonós / Cselló", "🎺 Orgona / Rézfúvós"]
        )

    clef_val = "treble" if clef_choice.startswith("Violinkulcs") else "bass"
    beats_map = {
        "Negyed (1 ütem)": 1.0,
        "Fél (2 ütem)": 2.0,
        "Egész (4 ütem)": 4.0,
        "Nyolcad (0.5 ütem)": 0.5,
        "Triola (0.33 ütem)": 0.33,
    }
    beats_val = beats_map[rhythm_choice]
    inst_map = {
        "🎹 Akusztikus Zongora": "piano",
        "🎻 Vonós / Cselló": "strings",
        "🎺 Orgona / Rézfúvós": "organ",
    }
    wave_val = inst_map[wave_choice]

    html_editor = f"""
    <div style="background:#ffffff;border:1px solid #cbd5e1;border-radius:14px;padding:18px;font-family:sans-serif;color:#0f172a;">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:14px;">
        <div style="display:flex;gap:10px;align-items:center;">
          <button id="btn_play" style="background:#16a34a;color:white;border:none;padding:10px 18px;border-radius:8px;font-size:15px;font-weight:600;cursor:pointer;">
            ▶️ Visszahallgatás
          </button>
          <button id="btn_undo" style="background:#f59e0b;color:white;border:none;padding:10px 14px;border-radius:8px;font-size:14px;font-weight:600;cursor:pointer;">
            ↩️ Utolsó törlése
          </button>
          <button id="btn_clear" style="background:#ef4444;color:white;border:none;padding:10px 14px;border-radius:8px;font-size:14px;font-weight:600;cursor:pointer;">
            🗑️ Összes törlése
          </button>
        </div>

        <div id="hover_badge" style="background:#eff6ff;border:1px solid #93c5fd;color:#1e3a8a;padding:8px 16px;border-radius:8px;font-size:15px;font-weight:600;min-width:290px;text-align:center;">
          🎯 Vidd az egeret a kottavonalakra!
        </div>
      </div>

      <canvas id="staff_canvas" width="880" height="230" style="width:100%;height:230px;cursor:crosshair;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;display:block;"></canvas>

      <div style="margin-top:12px;font-size:14px;color:#475569;display:flex;justify-content:space-between;">
        <div><b>Berajzolt kotta:</b> <span id="note_sequence_text" style="color:#0f172a;font-weight:600;">(Kattints a kottára a rajzoláshoz!)</span></div>
        <div style="color:#16a34a;font-weight:600;">🎹 Beépített akusztikus zongoramotor kész</div>
      </div>
    </div>

    <script>
    (function() {{
      const clef = "{clef_val}";
      const currentBeats = {beats_val};
      const waveType = "{wave_val}";

      const canvas = document.getElementById("staff_canvas");
      const ctx2d = canvas.getContext("2d");
      const badge = document.getElementById("hover_badge");
      const seqText = document.getElementById("note_sequence_text");

      const bottomLineY = 137;
      const halfStepPx = 9;
      const treblePosMap = {{
        "-1": {{ name: "C4 (alsó pótvonal)", short: "C4", midi: 60 }},
        "-0.5": {{ name: "D4 (1. vonal alatt)", short: "D4", midi: 62 }},
        "0": {{ name: "E4 (1. vonal)", short: "E4", midi: 64 }},
        "0.5": {{ name: "F4 (1. vonalköz)", short: "F4", midi: 65 }},
        "1": {{ name: "G4 (2. vonal)", short: "G4", midi: 67 }},
        "1.5": {{ name: "A4 (2. vonalköz)", short: "A4", midi: 69 }},
        "2": {{ name: "H4 (3. vonal)", short: "H4", midi: 71 }},
        "2.5": {{ name: "C5 (3. vonalköz)", short: "C5", midi: 72 }},
        "3": {{ name: "D5 (4. vonal)", short: "D5", midi: 74 }},
        "3.5": {{ name: "E5 (4. vonalköz)", short: "E5", midi: 76 }},
        "4": {{ name: "F5 (5. vonal)", short: "F5", midi: 77 }},
        "4.5": {{ name: "G5 (5. vonal felett)", short: "G5", midi: 79 }},
        "5": {{ name: "A5 (felső pótvonal)", short: "A5", midi: 81 }}
      }};

      const bassPosMap = {{
        "-1": {{ name: "E2 (alsó pótvonal)", short: "E2", midi: 40 }},
        "-0.5": {{ name: "F2 (1. vonal alatt)", short: "F2", midi: 41 }},
        "0": {{ name: "G2 (1. vonal)", short: "G2", midi: 43 }},
        "0.5": {{ name: "A2 (1. vonalköz)", short: "A2", midi: 45 }},
        "1": {{ name: "H2 (2. vonal)", short: "H2", midi: 47 }},
        "1.5": {{ name: "C3 (2. vonalköz)", short: "C3", midi: 48 }},
        "2": {{ name: "D3 (3. vonal)", short: "D3", midi: 50 }},
        "2.5": {{ name: "E3 (3. vonalköz)", short: "E3", midi: 52 }},
        "3": {{ name: "F3 (4. vonal)", short: "F3", midi: 53 }},
        "3.5": {{ name: "G3 (4. vonalköz)", short: "G3", midi: 55 }},
        "4": {{ name: "A3 (5. vonal)", short: "A3", midi: 57 }},
        "4.5": {{ name: "H3 (5. vonal felett)", short: "H3", midi: 59 }},
        "5": {{ name: "C4 (felső pótvonal)", short: "C4", midi: 60 }}
      }};

      const activeMap = clef === "treble" ? treblePosMap : bassPosMap;
      let notes = [];
      let hoverPos = null;
      let playingIndex = -1;
      let sharedAudioCtx = null;

      function getAudioCtx() {{
        if (!sharedAudioCtx) {{
          const AudioCtx = window.AudioContext || window.webkitAudioContext;
          sharedAudioCtx = new AudioCtx();
        }}
        if (sharedAudioCtx.state === "suspended") sharedAudioCtx.resume();
        return sharedAudioCtx;
      }}

      function midiToFreq(midi) {{
        return 440 * Math.pow(2, (midi - 69) / 12);
      }}

      function triggerInstrumentNote(actx, midi, startTime, durationSec, mode) {{
        const freq = midiToFreq(midi);
        const masterGain = actx.createGain();
        masterGain.connect(actx.destination);

        if (mode === "piano") {{
          const partials = [
            {{ ratio: 1, amp: 0.24, type: "triangle" }},
            {{ ratio: 2, amp: 0.10, type: "sine" }},
            {{ ratio: 3, amp: 0.04, type: "sine" }}
          ];
          partials.forEach(p => {{
            const osc = actx.createOscillator();
            const g = actx.createGain();
            osc.type = p.type;
            osc.frequency.setValueAtTime(freq * p.ratio, startTime);
            g.gain.setValueAtTime(0.0001, startTime);
            g.gain.linearRampToValueAtTime(p.amp, startTime + 0.012);
            g.gain.exponentialRampToValueAtTime(0.0001, startTime + durationSec + 0.45);
            osc.connect(g);
            g.connect(masterGain);
            osc.start(startTime);
            osc.stop(startTime + durationSec + 0.5);
          }});
        }} else {{
          const osc = actx.createOscillator();
          osc.type = mode === "strings" ? "sawtooth" : "square";
          osc.frequency.setValueAtTime(freq, startTime);
          const filter = actx.createBiquadFilter();
          filter.type = "lowpass";
          filter.frequency.setValueAtTime(mode === "strings" ? 1400 : 1900, startTime);

          masterGain.gain.setValueAtTime(0.0001, startTime);
          masterGain.gain.linearRampToValueAtTime(0.16, startTime + 0.08);
          masterGain.gain.exponentialRampToValueAtTime(0.0001, startTime + durationSec + 0.2);

          osc.connect(filter);
          filter.connect(masterGain);
          osc.start(startTime);
          osc.stop(startTime + durationSec + 0.25);
        }}
      }}

      function drawNote(cx, pos, beats, color, alpha) {{
        ctx2d.save();
        ctx2d.globalAlpha = alpha;
        ctx2d.strokeStyle = color;
        ctx2d.fillStyle = color;
        ctx2d.lineWidth = 2;

        const cy = bottomLineY - (pos * 2 * halfStepPx);

        if (pos <= -1.0) {{
          for (let p = -1.0; p >= pos; p -= 1.0) {{
            const ly = bottomLineY - (p * 2 * halfStepPx);
            ctx2d.beginPath(); ctx2d.moveTo(cx - 18, ly); ctx2d.lineTo(cx + 18, ly); ctx2d.stroke();
          }}
        }}
        if (pos >= 5.0) {{
          for (let p = 5.0; p <= pos; p += 1.0) {{
            const ly = bottomLineY - (p * 2 * halfStepPx);
            ctx2d.beginPath(); ctx2d.moveTo(cx - 18, ly); ctx2d.lineTo(cx + 18, ly); ctx2d.stroke();
          }}
        }}

        const isWhole = beats >= 4;
        const isHalf = beats >= 2 && beats < 4;

        ctx2d.beginPath();
        ctx2d.ellipse(cx, cy, 11, 8, -0.2, 0, Math.PI * 2);
        if (isWhole || isHalf) {{
          ctx2d.fillStyle = "#ffffff";
          ctx2d.fill();
          ctx2d.stroke();
        }} else {{
          ctx2d.fill();
        }}

        if (!isWhole) {{
          const up = cy >= 101;
          const sx = up ? cx + 10 : cx - 10;
          const sy2 = up ? cy - 42 : cy + 42;
          ctx2d.beginPath(); ctx2d.moveTo(sx, cy); ctx2d.lineTo(sx, sy2); ctx2d.stroke();
          if (beats <= 0.5) {{
            const fy = up ? sy2 + 12 : sy2 - 12;
            ctx2d.beginPath(); ctx2d.moveTo(sx, sy2); ctx2d.lineTo(sx + 10, fy); ctx2d.stroke();
          }}
        }}
        ctx2d.restore();
      }}

      function render() {{
        ctx2d.clearRect(0, 0, canvas.width, canvas.height);

        ctx2d.strokeStyle = "#475569";
        ctx2d.lineWidth = 1.6;
        for (let i = 0; i < 5; i++) {{
          const y = 65 + i * 18;
          ctx2d.beginPath(); ctx2d.moveTo(30, y); ctx2d.lineTo(850, y); ctx2d.stroke();
        }}

        ctx2d.fillStyle = "#0f172a";
        ctx2d.font = "62px serif";
        ctx2d.fillText(clef === "treble" ? "𝄞" : "𝄢", 36, clef === "treble" ? 126 : 106);

        let xCursor = 125;
        notes.forEach((n, idx) => {{
          const isPlaying = idx === playingIndex;
          const noteColor = isPlaying ? "#ea580c" : "#0f172a";

          if (isPlaying) {{
            ctx2d.fillStyle = "#ffedd5";
            ctx2d.fillRect(xCursor - 22, 32, 44, 155);
          }}

          drawNote(xCursor, n.pos, n.beats, noteColor, 1.0);

          ctx2d.fillStyle = noteColor;
          ctx2d.font = "bold 13px sans-serif";
          ctx2d.textAlign = "center";
          ctx2d.fillText(n.short, xCursor, 185);

          ctx2d.fillStyle = "#64748b";
          ctx2d.font = "11px sans-serif";
          ctx2d.fillText(n.beats === 0.33 ? "triola" : (n.beats + " ü"), xCursor, 204);

          xCursor += 68;
        }});

        if (hoverPos !== null && notes.length < 10 && activeMap[String(hoverPos)]) {{
          drawNote(xCursor, hoverPos, currentBeats, "#2563eb", 0.55);
          ctx2d.fillStyle = "#2563eb";
          ctx2d.font = "bold 13px sans-serif";
          ctx2d.textAlign = "center";
          ctx2d.fillText(activeMap[String(hoverPos)].short, xCursor, 185);
        }}

        seqText.textContent = notes.length === 0
          ? "(Még üres – kattints a kottára a rajzoláshoz!)"
          : notes.map((n, i) => `${{i+1}}. ${{n.short}} (${{n.beats}}ü)`).join("  →  ");
      }}

      function getSnappedPos(evt) {{
        const rect = canvas.getBoundingClientRect();
        const scaleY = canvas.height / rect.height;
        const y = (evt.clientY - rect.top) * scaleY;
        const rawPos = (bottomLineY - y) / (2 * halfStepPx);
        const snapped = Math.round(rawPos * 2) / 2;
        return Math.max(-1, Math.min(5, snapped));
      }}

      canvas.addEventListener("mousemove", (evt) => {{
        const pos = getSnappedPos(evt);
        hoverPos = pos;
        const info = activeMap[String(pos)];
        if (info) badge.innerHTML = `🎯 Jelenlegi pozíció: <b>${{info.name}}</b>`;
        render();
      }});

      canvas.addEventListener("mouseleave", () => {{
        hoverPos = null;
        badge.innerHTML = "🎯 Vidd az egeret a kottavonalakra!";
        render();
      }});

      canvas.addEventListener("click", (evt) => {{
        if (notes.length >= 10) return;
        const pos = getSnappedPos(evt);
        const info = activeMap[String(pos)];
        if (info) {{
          notes.push({{ pos: pos, beats: currentBeats, name: info.name, short: info.short, midi: info.midi }});
          const actx = getAudioCtx();
          triggerInstrumentNote(actx, info.midi, actx.currentTime, 0.45, waveType);
          render();
        }}
      }});

      document.getElementById("btn_undo").onclick = () => {{ notes.pop(); playingIndex = -1; render(); }};
      document.getElementById("btn_clear").onclick = () => {{ notes = []; playingIndex = -1; render(); }};

      document.getElementById("btn_play").onclick = () => {{
        if (notes.length === 0) return;
        const actx = getAudioCtx();
        let t = actx.currentTime + 0.05;
        const beatSec = 0.48;

        notes.forEach((n, idx) => {{
          const dur = Math.max(0.2, n.beats * beatSec * 0.92);
          triggerInstrumentNote(actx, n.midi, t, dur, waveType);

          const ms = (t - actx.currentTime) * 1000;
          setTimeout(() => {{ playingIndex = idx; render(); }}, Math.max(0, ms));
          t += n.beats * beatSec;
        }});

        const endMs = (t - actx.currentTime) * 1000;
        setTimeout(() => {{ playingIndex = -1; render(); }}, Math.max(0, endMs + 60));
      }};

      render();
    }})();
    </script>
    """
    components.html(html_editor, height=345)

# ==============================================================================
# 2. FÜL: ZENEI ADALÉKANYAG-RAKTÁR & ÜTEMHATÁR-ŐRZŐ LABOR
# ==============================================================================
with tab2:
    st.header("📦 Zenei Adalékanyag-Raktár & Ütemhatár-Őrző Labor")
    st.write("Bármilyen zenei adalékanyagot (szünetet, triolát, nyújtást, nyolcadokat) betehetsz a kottába, de **a rendszer nem engedi, hogy kiszaladj a 4/4-es ütemből**!")

    source_mode = st.radio(
        "Forrás kiválasztása:",
        ["📚 Beépített 50 zongoramű", "📂 Saját teljes MIDI fájl (.mid) feltöltése"],
        horizontal=True,
    )

    if source_mode.startswith("📂"):
        with st.container(border=True):
            st.markdown("**🌐 Ingyenes MIDI kottatárak (tölts le egy `.mid` fájlt, majd húzd be alulra!):**")
            b_col1, b_col2, b_col3 = st.columns([1.2, 1.2, 1.6])
            with b_col1:
                st.link_button("🎵 BitMidi megnyitása", "https://bitmidi.com", use_container_width=True)
            with b_col2:
                st.link_button("🎼 Kunst der Fuge megnyitása", "https://kunstderfuge.com", use_container_width=True)
            with b_col3:
                show_embed = st.toggle("🖥️ Beépített böngészőablak mutatása", value=False)

            if show_embed:
                site_choice = st.radio("Melyik oldal jelenjen meg itt?", ["BitMidi", "Kunst der Fuge"], horizontal=True)
                target_url = "https://bitmidi.com" if site_choice == "BitMidi" else "https://kunstderfuge.com"
                components.iframe(target_url, height=420, scrolling=True)

        uploaded_mid = st.file_uploader("Tölts fel egy teljes .mid zongorafájlt:", type=["mid", "midi"])
        if uploaded_mid is not None:
            mid_bpm, full_melody = parse_midi_bytes(uploaded_mid.read())
            if not full_melody:
                st.error("Nem sikerült dallamhangokat kiolvasni ebből a MIDI fájlból.")
                st.stop()

            page_size = 32  # 4 kottasor / oldal (8 hang/sor)
            total_pages = max(1, (len(full_melody) + page_size - 1) // page_size)
            page_num = st.number_input(
                f"Kottaoldal kiválasztása (Összesen {len(full_melody)} hang, {total_pages} oldal):",
                min_value=1, max_value=total_pages, value=1
            )
            start_i = (page_num - 1) * page_size
            orig_raw = full_melody[start_i : start_i + page_size]
            base_tempo = max(50, min(190, mid_bpm))
            selected_piece_name = f"MIDI: {uploaded_mid.name} (Oldal {page_num})"
        else:
            st.info("👆 Nyisd meg valamelyik MIDI oldalt a fenti gombokkal, tölts le egy darabot, és húzd ide!")
            st.stop()

    else:
        f1, f2 = st.columns([1, 2])
        with f1:
            level_filter = st.radio("Nehézségi szint:", ["Mind (50)", "Kezdő", "Haladó", "Mester"], horizontal=True)
        with f2:
            filtered_names = [
                name for name, data in PIANO_PIECES.items()
                if level_filter == "Mind (50)" or data["level"] == level_filter
            ]
            selected_piece_name = st.selectbox("Válassz zongoraművet:", filtered_names)

        piece_data = PIANO_PIECES[selected_piece_name]
        orig_raw = list(piece_data["notes"])
        base_tempo = piece_data["tempo"]

    orig_raw = list(piece_data["notes"])
    base_tempo = piece_data["tempo"]

    # Darab inicializálása (1.0 ütemes alapegységekre / rugalmas listára)
    if "active_piece_v2" not in st.session_state or st.session_state.active_piece_v2 != selected_piece_name:
        st.session_state.active_piece_v2 = selected_piece_name
        st.session_state.orig_list_v2 = [{"note": n, "beats": float(b), "is_rest": False} for n, b in orig_raw]
        st.session_state.mod_list_v2 = [{"note": n, "beats": float(b), "is_rest": False} for n, b in orig_raw]
        st.session_state.mod_tempo_v2 = base_tempo
        st.session_state.selected_slot = 0

    orig_total_beats = round(sum(x["beats"] for x in st.session_state.orig_list_v2), 2)
    cur_total_beats = round(sum(x["beats"] for x in st.session_state.mod_list_v2), 2)
    free_beats = round(orig_total_beats - cur_total_beats, 2)

    # Felső kontroll és Ütem-Mérleg
    m_col1, m_col2, m_col3 = st.columns([2, 1.5, 1])
    with m_col1:
        st.session_state.mod_tempo_v2 = st.slider("Tempó (BPM):", 50, 190, st.session_state.mod_tempo_v2)
    with m_col2:
        if abs(free_beats) < 0.03:
            st.success(f"⚖️ **Ütem-mérleg: {cur_total_beats} / {orig_total_beats} ütem (Pontos!)**")
        else:
            st.warning(f"⚖️ **Ütem-mérleg: {cur_total_beats} / {orig_total_beats} ütem (Szabad hely: {free_beats} ü)**")
    with m_col3:
        if st.button("🔄 Eredeti visszaállítása", use_container_width=True):
            st.session_state.mod_list_v2 = [dict(x) for x in st.session_state.orig_list_v2]
            st.session_state.mod_tempo_v2 = base_tempo
            st.session_state.selected_slot = 0
            st.rerun()

    st.divider()

    # Kétoszlopos elrendezés: Balra a kotta elemei, Jobbra az Adalékanyag-Raktár
    left_col, right_col = st.columns([1.3, 1.7])

    with left_col:
        st.subheader("1. Válassz ki egy hangjegyet a darabból:")
        slot_labels = []
        for i, item in enumerate(st.session_state.mod_list_v2):
            icon = "🤫 SZÜNET" if item["is_rest"] else f"🎵 {item['note']}"
            b_txt = "triola (0.33ü)" if abs(item["beats"] - 0.33) < 0.02 else f"{item['beats']} ü"
            slot_labels.append(f"#{i+1}: {icon} — [{b_txt}]")

        safe_slot = min(st.session_state.selected_slot, len(slot_labels) - 1)
        picked_label = st.radio("Kattints a módosítandó pozícióra:", slot_labels, index=safe_slot)
        st.session_state.selected_slot = slot_labels.index(picked_label)

    with right_col:
        idx = st.session_state.selected_slot
        cur_item = st.session_state.mod_list_v2[idx]
        cur_beats = cur_item["beats"]
        # Mennyi ütemidő áll rendelkezésre ezen a helyen összesen (a jelenlegi hang + szabad ütemrész):
        available_space = round(cur_beats + free_beats, 2)

        st.subheader(f"2. Adalékanyag-Raktár (#{idx+1}. pozícióhoz)")
        st.caption(f"Ezen a helyen rendelkezésre álló ritmuskeret: **{available_space} ütem** (ami ennél hosszabb, azt a rendszer letiltja!).")

        # --- ADALÉKANYAG A: HANGMAGASSÁG / SZÜNET ---
        c_p1, c_p2 = st.columns(2)
        with c_p1:
            if not cur_item["is_rest"]:
                cur_n_idx = ALL_NOTE_NAMES.index(cur_item["note"]) if cur_item["note"] in ALL_NOTE_NAMES else 0
                new_n = st.selectbox("Hangmagasság cseréje:", ALL_NOTE_NAMES, index=cur_n_idx, key=f"v2_pitch_{idx}_{len(st.session_state.mod_list_v2)}")
                if new_n != cur_item["note"]:
                    st.session_state.mod_list_v2[idx]["note"] = new_n
                    st.rerun()
            else:
                st.info("Ez jelenleg egy **Szünet** (csend).")

        with c_p2:
            st.write("")
            if not cur_item["is_rest"]:
                if st.button("🤫 Átváltás SZÜNETRE (ugyanennyi ütem)", use_container_width=True):
                    st.session_state.mod_list_v2[idx]["is_rest"] = True
                    st.rerun()
            else:
                if st.button("🎵 Visszaállítás HANGJEGYRE (C4)", use_container_width=True):
                    st.session_state.mod_list_v2[idx]["is_rest"] = False
                    st.session_state.mod_list_v2[idx]["note"] = "C4"
                    st.rerun()

        st.markdown("**Ritmus-adalékanyagok (csak a beleférők aktívak!):**")

        # --- ADALÉKANYAG B: ÜTEM-SEMLEGES FELBONTÁSOK (TRIOLA / NYOLCADOK) ---
        b_col1, b_col2 = st.columns(2)
        with b_col1:
            # 1.0 ütemes negyed felbontása 3 db 0.33-as triolára (összeg marad 1.0!)
            can_triplet = (abs(cur_beats - 1.0) < 0.05) and (not cur_item["is_rest"])
            if st.button(
                "🎶 Triola-csoport (3 × 0.33 = 1.0 ü)",
                disabled=not can_triplet,
                use_container_width=True,
                help="Egy 1.0 ütemes negyed hangot 3 gyors triolára bont szét – így nem csúszik el az ütem!"
            ):
                base_n = cur_item["note"]
                n_idx = ALL_NOTE_NAMES.index(base_n) if base_n in ALL_NOTE_NAMES else 12
                up_n = ALL_NOTE_NAMES[min(len(ALL_NOTE_NAMES) - 1, n_idx + 2)]
                triplet_block = [
                    {"note": base_n, "beats": 0.33, "is_rest": False},
                    {"note": up_n, "beats": 0.34, "is_rest": False},
                    {"note": base_n, "beats": 0.33, "is_rest": False},
                ]
                st.session_state.mod_list_v2 = (
                    st.session_state.mod_list_v2[:idx] + triplet_block + st.session_state.mod_list_v2[idx + 1:]
                )
                st.rerun()

        with b_col2:
            # Felbontás 2 fél-idős hangra (pl. 1.0 -> 0.5 + 0.5)
            can_split = (cur_beats >= 0.5) and (not cur_item["is_rest"])
            half_b = round(cur_beats / 2.0, 2)
            if st.button(
                f"♪♪ Kettébontás (2 × {half_b} ü)",
                disabled=not can_split,
                use_container_width=True,
                help="Kettévágja a hangot két feleolyan hosszú hangra – az ütemidő pontosan ugyanannyi marad!"
            ):
                split_block = [
                    {"note": cur_item["note"], "beats": half_b, "is_rest": False},
                    {"note": cur_item["note"], "beats": half_b, "is_rest": False},
                ]
                st.session_state.mod_list_v2 = (
                    st.session_state.mod_list_v2[:idx] + split_block + st.session_state.mod_list_v2[idx + 1:]
                )
                st.rerun()

        # --- ADALÉKANYAG C: NYÚJTÁS ÉS HOSSZÚSÁG MÓDOSÍTÁS (ÜTEMHATÁR ELLENŐRZÉSSEL!) ---
        r_col1, r_col2, r_col3 = st.columns(3)
        with r_col1:
            # Nyújtás (+0.5 ütem ponttal): csak ha van szabad hely VAGY a következő hangból le tud venni 0.5-öt!
            has_next_donor = (idx + 1 < len(st.session_state.mod_list_v2)) and (st.session_state.mod_list_v2[idx + 1]["beats"] > 0.5)
            can_extend = (free_beats >= 0.48) or has_next_donor
            if st.button(
                "♩. Nyújtás (+0.5 ü pont)",
                disabled=not can_extend,
                use_container_width=True,
                help="Megnyújtja a hangot +0.5 ütemmel (ponttal). Ha nincs szabad hely, a következő hangból vesz el 0.5 ütemet, hogy az ütemben maradj!"
            ):
                if free_beats >= 0.48:
                    st.session_state.mod_list_v2[idx]["beats"] = round(cur_beats + 0.5, 2)
                elif has_next_donor:
                    st.session_state.mod_list_v2[idx]["beats"] = round(cur_beats + 0.5, 2)
                    st.session_state.mod_list_v2[idx + 1]["beats"] = round(st.session_state.mod_list_v2[idx + 1]["beats"] - 0.5, 2)
                st.rerun()

        with r_col2:
            # Rövidítés (-0.5 ütem -> felszabadít 0.5 ütemet a raktárba!)
            can_shorten = cur_beats > 0.5
            if st.button(
                "✂️ Rövidítés (-0.5 ü)",
                disabled=not can_shorten,
                use_container_width=True,
                help="Lerövidíti a hangot 0.5 ütemmel, így felszabadul 0.5 ütemnyi hely a mérlegben!"
            ):
                st.session_state.mod_list_v2[idx]["beats"] = round(cur_beats - 0.5, 2)
                st.rerun()

        with r_col3:
            # Szabad hely kitöltése szünettel
            if st.button(
                f"➕ Szünet beszúrása ({free_beats} ü)",
                disabled=(free_beats < 0.24),
                use_container_width=True,
                help="A felszabadult ütemidőt pontosan kitölti egy szünetjellel!"
            ):
                st.session_state.mod_list_v2.insert(idx + 1, {"note": "C4", "beats": free_beats, "is_rest": True})
                st.rerun()
    st.divider()
    st.subheader("🎼 Kotta & Zongora Lejátszó (Eredeti vs. Adalékanyagokkal módosított)")

    orig_payload_v2 = [
        {
            "note": x["note"],
            "beats": float(x["beats"]),
            "is_rest": bool(x["is_rest"]),
            "midi": NOTE_SPECS.get(x["note"], NOTE_SPECS["C4"])["midi"],
            "pos": NOTE_SPECS.get(x["note"], NOTE_SPECS["C4"])["pos"],
        }
        for x in st.session_state.orig_list_v2
    ]
    mod_payload_v2 = [
        {
            "note": x["note"],
            "beats": float(x["beats"]),
            "is_rest": bool(x["is_rest"]),
            "midi": NOTE_SPECS.get(x["note"], NOTE_SPECS["C4"])["midi"],
            "pos": NOTE_SPECS.get(x["note"], NOTE_SPECS["C4"])["pos"],
        }
        for x in st.session_state.mod_list_v2
    ]

    orig_json_v2 = json.dumps(orig_payload_v2)
    mod_json_v2 = json.dumps(mod_payload_v2)
    tempo_v2 = int(st.session_state.mod_tempo_v2)

    html_lab_v2 = f"""
    <div style="background:#ffffff;border:1px solid #cbd5e1;border-radius:14px;padding:18px;font-family:sans-serif;color:#0f172a;">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:14px;">
        <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center;">
          <button id="v2_play_orig" style="background:#334155;color:white;border:none;padding:10px 18px;border-radius:8px;font-size:15px;font-weight:600;cursor:pointer;">
            🎼 Eredeti darab lejátszása
          </button>
          <button id="v2_play_mod" style="background:#7c3aed;color:white;border:none;padding:10px 18px;border-radius:8px;font-size:15px;font-weight:600;cursor:pointer;">
            ✨ Módosított verzió lejátszása
          </button>
        </div>
        <span id="v2_status" style="font-size:14px;font-weight:600;color:#16a34a;">🎹 Zongora kész ({tempo_v2} BPM) • • = nyújtás • 3 = triola • 𝄽 = szünet</span>
      </div>

      <canvas id="v2_canvas" width="960" height="240" style="width:100%;height:240px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;display:block;"></canvas>
    </div>

    <script>
    (function() {{
      const origList = {orig_json_v2};
      const modList = {mod_json_v2};
      const tempo = {tempo_v2};

      const canvas = document.getElementById("v2_canvas");
      const ctx2d = canvas.getContext("2d");
      const statusEl = document.getElementById("v2_status");

      const bottomLineY = 135;
      const halfStepPx = 8.5;

      let activeMode = "mod";
      let activeIdx = -1;
      let sharedAudioCtx = null;

      function getAudioCtx() {{
        if (!sharedAudioCtx) {{
          const AudioCtx = window.AudioContext || window.webkitAudioContext;
          sharedAudioCtx = new AudioCtx();
        }}
        if (sharedAudioCtx.state === "suspended") sharedAudioCtx.resume();
        return sharedAudioCtx;
      }}

      function midiToFreq(midi) {{
        return 440 * Math.pow(2, (midi - 69) / 12);
      }}

      function triggerPianoNote(actx, midi, startTime, durationSec) {{
        const freq = midiToFreq(midi);
        const partials = [
          {{ ratio: 1, amp: 0.24, type: "triangle" }},
          {{ ratio: 2, amp: 0.10, type: "sine" }},
          {{ ratio: 3, amp: 0.04, type: "sine" }}
        ];
        partials.forEach(p => {{
          const osc = actx.createOscillator();
          const g = actx.createGain();
          osc.type = p.type;
          osc.frequency.setValueAtTime(freq * p.ratio, startTime);
          g.gain.setValueAtTime(0.0001, startTime);
          g.gain.linearRampToValueAtTime(p.amp, startTime + 0.012);
          g.gain.exponentialRampToValueAtTime(0.0001, startTime + durationSec + 0.45);
          osc.connect(g);
          g.connect(actx.destination);
          osc.start(startTime);
          osc.stop(startTime + durationSec + 0.5);
        }});
      }}

      function renderV2() {{
        ctx2d.clearRect(0, 0, canvas.width, canvas.height);

        // 5 kottavonal
        ctx2d.strokeStyle = "#475569";
        ctx2d.lineWidth = 1.5;
        for (let i = 0; i < 5; i++) {{
          const y = 67 + i * 17;
          ctx2d.beginPath(); ctx2d.moveTo(25, y); ctx2d.lineTo(935, y); ctx2d.stroke();
        }}

        // Violinkulcs
        ctx2d.fillStyle = "#0f172a";
        ctx2d.font = "58px serif";
        ctx2d.textAlign = "left";
        ctx2d.fillText("𝄞", 32, 125);

        const list = activeMode === "orig" ? origList : modList;
        const stepX = Math.min(72, Math.max(42, 810 / Math.max(list.length, 1)));
        let x = 100;

        list.forEach((item, i) => {{
          const origItem = origList[i];
          const isDiff = origItem
            ? (item.note !== origItem.note || item.is_rest !== origItem.is_rest || Math.abs(item.beats - origItem.beats) > 0.02)
            : true;
          const isPlaying = i === activeIdx;
          const color = isPlaying ? "#ea580c" : (activeMode === "mod" && isDiff ? "#7c3aed" : "#0f172a");

          if (isPlaying) {{
            ctx2d.fillStyle = "#ffedd5";
            ctx2d.fillRect(x - 18, 30, 36, 165);
          }}

          ctx2d.strokeStyle = color;
          ctx2d.fillStyle = color;
          ctx2d.lineWidth = 2;
          ctx2d.textAlign = "center";

          const isTriplet = Math.abs(item.beats - 0.33) < 0.03 || Math.abs(item.beats - 0.34) < 0.03;
          const isDotted = Math.abs(item.beats - 1.5) < 0.03 || Math.abs(item.beats - 3.0) < 0.03;

          if (item.is_rest) {{
            // Szünetjel kirajzolása (középen a vonalrendszerben)
            ctx2d.font = "bold 28px serif";
            ctx2d.fillText("𝄽", x, 108);
            ctx2d.font = "bold 11px sans-serif";
            ctx2d.fillText("SZÜNET", x, 190);
            ctx2d.fillStyle = "#64748b";
            ctx2d.font = "10px sans-serif";
            ctx2d.fillText(item.beats + "ü", x, 207);
          }} else {{
            const cy = bottomLineY - (item.pos * 2 * halfStepPx);

            // Pótvonalak
            if (item.pos <= -2.0) {{
              for (let p = -2.0; p >= item.pos; p -= 1.0) {{
                const ly = bottomLineY - (p * 2 * halfStepPx);
                ctx2d.beginPath(); ctx2d.moveTo(x - 14, ly); ctx2d.lineTo(x + 14, ly); ctx2d.stroke();
              }}
            }}
            if (item.pos >= 5.0) {{
              for (let p = 5.0; p <= item.pos; p += 1.0) {{
                const ly = bottomLineY - (p * 2 * halfStepPx);
                ctx2d.beginPath(); ctx2d.moveTo(x - 14, ly); ctx2d.lineTo(x + 14, ly); ctx2d.stroke();
              }}
            }}

            // Hangfej
            const hollow = item.beats >= 2.0 && !isDotted;
            ctx2d.beginPath();
            ctx2d.ellipse(x, cy, 8.5, 6.5, -0.2, 0, Math.PI * 2);
            if (hollow) {{
              ctx2d.fillStyle = "#ffffff";
              ctx2d.fill();
              ctx2d.stroke();
            }} else {{
              ctx2d.fill();
            }}

            // Nyújtási pont (•) a hangfej mellett
            if (isDotted) {{
              ctx2d.beginPath();
              ctx2d.arc(x + 13, cy - 1, 2.8, 0, Math.PI * 2);
              ctx2d.fill();
            }}

            // Szár és zászló
            if (item.beats < 4.0) {{
              const up = cy >= 100;
              const sx = up ? x + 8 : x - 8;
              const sy2 = up ? cy - 35 : cy + 35;
              ctx2d.beginPath(); ctx2d.moveTo(sx, cy); ctx2d.lineTo(sx, sy2); ctx2d.stroke();
              if (item.beats <= 0.5) {{
                const fy = up ? sy2 + 9 : sy2 - 9;
                ctx2d.beginPath(); ctx2d.moveTo(sx, sy2); ctx2d.lineTo(sx + 8, fy); ctx2d.stroke();
              }}
            }}

            // Triola "3"-as jelzés
            if (isTriplet) {{
              ctx2d.fillStyle = "#ea580c";
              ctx2d.font = "bold 12px sans-serif";
              ctx2d.fillText("3", x, 48);
            }}

            // Feliratok alul
            ctx2d.fillStyle = color;
            ctx2d.font = "bold 11.5px sans-serif";
            ctx2d.fillText(item.note, x, 190);

            ctx2d.fillStyle = "#64748b";
            ctx2d.font = "10px sans-serif";
            const badgeLabel = isTriplet ? "triola" : (isDotted ? item.beats + "ü (•)" : item.beats + "ü");
            ctx2d.fillText(badgeLabel, x, 207);
          }}

          x += stepX;
        }});
      }}

      function playV2(mode) {{
        activeMode = mode;
        const list = mode === "orig" ? origList : modList;
        if (!list.length) return;

        const actx = getAudioCtx();
        const beatSec = 60.0 / tempo;
        let t = actx.currentTime + 0.06;

        statusEl.textContent = mode === "orig" ? "🎼 Eredeti darab szól..." : "✨ Módosított verzió szól...";

        list.forEach((item, idx) => {{
          const dur = Math.max(0.14, item.beats * beatSec * 0.90);
          if (!item.is_rest) {{
            triggerPianoNote(actx, item.midi, t, dur);
          }}

          const ms = (t - actx.currentTime) * 1000;
          setTimeout(() => {{ activeIdx = idx; renderV2(); }}, Math.max(0, ms));
          t += item.beats * beatSec;
        }});

        const totalMs = (t - actx.currentTime) * 1000;
        setTimeout(() => {{
          activeIdx = -1;
          statusEl.textContent = "🎹 Zongora kész (" + tempo + " BPM) • • = nyújtás • 3 = triola • 𝄽 = szünet";
          renderV2();
        }}, Math.max(0, totalMs + 80));
      }}

      document.getElementById("v2_play_orig").onclick = () => playV2("orig");
      document.getElementById("v2_play_mod").onclick = () => playV2("mod");

      renderV2();
    }})();
    </script>
    """
    components.html(html_lab_v2, height=310)
