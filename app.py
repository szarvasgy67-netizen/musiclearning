import json
import streamlit as st
import streamlit.components.v1 as components
from piano_db import PIANO_PIECES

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
# 2. FÜL: ZONGORA REMIX & KÍSÉRLETEZŐ LABOR (50 MŰ)
# ==============================================================================
with tab2:
    st.header("🎹 Zongora Remix & Kísérletező Labor (50 mű)")
    st.write("Válassz egy zongoraművet, írd át a hangjait vagy ritmusát (triolák, nyújtások), és hallgasd meg az eredetit vs. módosítottat!")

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
    orig_notes = list(piece_data["notes"])
    base_tempo = piece_data["tempo"]

    if "active_piece" not in st.session_state or st.session_state.active_piece != selected_piece_name:
        st.session_state.active_piece = selected_piece_name
        st.session_state.mod_notes = [{"note": n, "beats": float(b)} for n, b in orig_notes]
        st.session_state.mod_tempo = base_tempo

    col_t1, col_t2, col_t3 = st.columns([2, 1, 1])
    with col_t1:
        st.session_state.mod_tempo = st.slider("Tempó (BPM):", min_value=50, max_value=190, value=st.session_state.mod_tempo)
    with col_t2:
        if st.button("🔄 Eredeti visszaállítása", use_container_width=True):
            st.session_state.mod_notes = [{"note": n, "beats": float(b)} for n, b in orig_notes]
            st.session_state.mod_tempo = base_tempo
            st.rerun()
    with col_t3:
        st.metric("Eredeti tempó", f"{base_tempo} BPM")

    st.subheader("🛠️ Beleavatkozás a darabba (hang, ritmus, triola, nyújtás)")

    rhythm_presets = {
        "Nyolcad (0.5)": 0.5,
        "Negyed (1.0)": 1.0,
        "Fél (2.0)": 2.0,
        "Nyújtott fél (3.0)": 3.0,
        "Egész (4.0)": 4.0,
        "Triola (0.33)": 0.33,
    }

    for idx, item in enumerate(st.session_state.mod_notes):
        orig_n, orig_b = orig_notes[idx]
        cur_n = item["note"]
        cur_b = item["beats"]
        changed = (cur_n != orig_n) or (abs(cur_b - orig_b) > 0.02)

        row_cols = st.columns([1.2, 2.2, 2.4, 1.3, 1.3, 1.6])
        with row_cols[0]:
            tag = "✨ Mód." if changed else "🎼 Ered."
            st.markdown(f"**#{idx + 1}** {tag}<br><small>Ered: `{orig_n}` ({orig_b}ü)</small>", unsafe_allow_html=True)

        with row_cols[1]:
            safe_idx = ALL_NOTE_NAMES.index(cur_n) if cur_n in ALL_NOTE_NAMES else 0
            new_note = st.selectbox(
                f"Hang #{idx + 1}",
                ALL_NOTE_NAMES,
                index=safe_idx,
                key=f"note_{selected_piece_name}_{idx}",
                label_visibility="collapsed",
            )
            st.session_state.mod_notes[idx]["note"] = new_note

        with row_cols[2]:
            preset_keys = list(rhythm_presets.keys())
            closest_key = min(preset_keys, key=lambda k: abs(rhythm_presets[k] - cur_b))
            new_preset = st.selectbox(
                f"Ritmus #{idx + 1}",
                preset_keys,
                index=preset_keys.index(closest_key),
                key=f"rhythm_{selected_piece_name}_{idx}",
                label_visibility="collapsed",
            )
            st.session_state.mod_notes[idx]["beats"] = rhythm_presets[new_preset]

        with row_cols[3]:
            if st.button("🎶 Triola", key=f"trip_{selected_piece_name}_{idx}", use_container_width=True):
                st.session_state.mod_notes[idx]["beats"] = 0.33
                st.rerun()

        with row_cols[4]:
            if st.button("〰️ Nyújt (+1ü)", key=f"ext_{selected_piece_name}_{idx}", use_container_width=True):
                st.session_state.mod_notes[idx]["beats"] = round(min(6.0, st.session_state.mod_notes[idx]["beats"] + 1.0), 2)
                st.rerun()

        with row_cols[5]:
            st.caption(f"Aktuális: **{st.session_state.mod_notes[idx]['note']}** ({st.session_state.mod_notes[idx]['beats']}ü)")
    # --- AKUSZTIKUS ZONGORÁS KOTTAMEGJELENÍTÉS + EREDETI VS. MÓDOSÍTOTT LEJÁTSZÓ ---
    orig_payload = [
        {"note": n, "beats": float(b), "midi": NOTE_SPECS.get(n, NOTE_SPECS["C4"])["midi"], "pos": NOTE_SPECS.get(n, NOTE_SPECS["C4"])["pos"]}
        for n, b in orig_notes
    ]
    mod_payload = [
        {
            "note": item["note"],
            "beats": float(item["beats"]),
            "midi": NOTE_SPECS.get(item["note"], NOTE_SPECS["C4"])["midi"],
            "pos": NOTE_SPECS.get(item["note"], NOTE_SPECS["C4"])["pos"],
        }
        for item in st.session_state.mod_notes
    ]

    orig_json = json.dumps(orig_payload)
    mod_json = json.dumps(mod_payload)
    tempo_val = int(st.session_state.mod_tempo)

    html_lab = f"""
    <div style="background:#ffffff;border:1px solid #cbd5e1;border-radius:14px;padding:18px;font-family:sans-serif;color:#0f172a;margin-top:14px;">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:14px;">
        <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center;">
          <button id="play_orig" style="background:#334155;color:white;border:none;padding:10px 18px;border-radius:8px;font-size:15px;font-weight:600;cursor:pointer;">
            🎼 Eredeti darab lejátszása
          </button>
          <button id="play_mod" style="background:#7c3aed;color:white;border:none;padding:10px 18px;border-radius:8px;font-size:15px;font-weight:600;cursor:pointer;">
            ✨ Módosított verzió lejátszása
          </button>
        </div>
        <span id="lab_status" style="font-size:14px;font-weight:600;color:#16a34a;">🎹 Akusztikus zongora kész ({tempo_val} BPM)</span>
      </div>

      <canvas id="lab_canvas" width="920" height="225" style="width:100%;height:225px;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;display:block;"></canvas>
    </div>

    <script>
    (function() {{
      const origNotes = {orig_json};
      const modNotes = {mod_json};
      const tempo = {tempo_val};

      const canvas = document.getElementById("lab_canvas");
      const ctx2d = canvas.getContext("2d");
      const statusEl = document.getElementById("lab_status");
      const bottomLineY = 132;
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

      function renderLab() {{
        ctx2d.clearRect(0, 0, canvas.width, canvas.height);

        ctx2d.strokeStyle = "#475569";
        ctx2d.lineWidth = 1.5;
        for (let i = 0; i < 5; i++) {{
          const y = 64 + i * 17;
          ctx2d.beginPath(); ctx2d.moveTo(25, y); ctx2d.lineTo(895, y); ctx2d.stroke();
        }}

        ctx2d.fillStyle = "#0f172a";
        ctx2d.font = "58px serif";
        ctx2d.fillText("𝄞", 32, 122);

        const list = activeMode === "orig" ? origNotes : modNotes;
        let x = 105;

        list.forEach((n, i) => {{
          const isDiff = (n.note !== origNotes[i].note) || (Math.abs(n.beats - origNotes[i].beats) > 0.02);
          const isPlaying = i === activeIdx;
          const color = isPlaying ? "#ea580c" : (activeMode === "mod" && isDiff ? "#7c3aed" : "#0f172a");
          const cy = bottomLineY - (n.pos * 2 * halfStepPx);

          if (isPlaying) {{
            ctx2d.fillStyle = "#ffedd5";
            ctx2d.fillRect(x - 20, 30, 40, 155);
          }}

          ctx2d.strokeStyle = color;
          ctx2d.fillStyle = color;
          ctx2d.lineWidth = 2;

          if (n.pos <= -2.0) {{
            for (let p = -2.0; p >= n.pos; p -= 1.0) {{
              const ly = bottomLineY - (p * 2 * halfStepPx);
              ctx2d.beginPath(); ctx2d.moveTo(x - 15, ly); ctx2d.lineTo(x + 15, ly); ctx2d.stroke();
            }}
          }}
          if (n.pos >= 5.0) {{
            for (let p = 5.0; p <= n.pos; p += 1.0) {{
              const ly = bottomLineY - (p * 2 * halfStepPx);
              ctx2d.beginPath(); ctx2d.moveTo(x - 15, ly); ctx2d.lineTo(x + 15, ly); ctx2d.stroke();
            }}
          }}

          const hollow = n.beats >= 2.0;
          ctx2d.beginPath();
          ctx2d.ellipse(x, cy, 9.5, 7, -0.2, 0, Math.PI * 2);
          if (hollow) {{
            ctx2d.fillStyle = "#ffffff";
            ctx2d.fill();
            ctx2d.stroke();
          }} else {{
            ctx2d.fill();
          }}

          if (n.beats < 4.0) {{
            const up = cy >= 98;
            const sx = up ? x + 8.8 : x - 8.8;
            const sy2 = up ? cy - 38 : cy + 38;
            ctx2d.beginPath(); ctx2d.moveTo(sx, cy); ctx2d.lineTo(sx, sy2); ctx2d.stroke();
            if (n.beats <= 0.5) {{
              const fy = up ? sy2 + 10 : sy2 - 10;
              ctx2d.beginPath(); ctx2d.moveTo(sx, sy2); ctx2d.lineTo(sx + 9, fy); ctx2d.stroke();
            }}
          }}

          ctx2d.fillStyle = color;
          ctx2d.font = "bold 12px sans-serif";
          ctx2d.textAlign = "center";
          ctx2d.fillText(n.note, x, 182);

          ctx2d.fillStyle = "#64748b";
          ctx2d.font = "10.5px sans-serif";
          ctx2d.fillText(n.beats === 0.33 ? "triola" : (n.beats + "ü"), x, 199);

          x += Math.min(82, Math.max(58, 760 / Math.max(list.length, 1)));
        }});
      }}

      function playSequence(mode) {{
        activeMode = mode;
        const list = mode === "orig" ? origNotes : modNotes;
        if (!list.length) return;

        const actx = getAudioCtx();
        const beatSec = 60.0 / tempo;
        let t = actx.currentTime + 0.06;

        statusEl.textContent = mode === "orig" ? "🎼 Eredeti darab szól..." : "✨ Módosított verzió szól...";

        list.forEach((n, idx) => {{
          const dur = Math.max(0.16, n.beats * beatSec * 0.92);
          triggerPianoNote(actx, n.midi, t, dur);

          const ms = (t - actx.currentTime) * 1000;
          setTimeout(() => {{ activeIdx = idx; renderLab(); }}, Math.max(0, ms));
          t += n.beats * beatSec;
        }});

        const totalMs = (t - actx.currentTime) * 1000;
        setTimeout(() => {{
          activeIdx = -1;
          statusEl.textContent = "🎹 Akusztikus zongora kész (" + tempo + " BPM)";
          renderLab();
        }}, Math.max(0, totalMs + 80));
      }}

      document.getElementById("play_orig").onclick = () => playSequence("orig");
      document.getElementById("play_mod").onclick = () => playSequence("mod");

      renderLab();
    }})();
    </script>
    """
    components.html(html_lab, height=305)
