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

st.title("🎼 Interaktív Kottarajzoló & Zongora Kísérletező Labor")
st.caption("Rajzolj közvetlenül a kottára, vagy nyúlj bele 50 klasszikus zongoraműbe (triolák, nyújtások, hangcsere)!")

tab1, tab2 = st.tabs([
    "✏️ 1. Kattintós Kottarajzoló (Élő kurzorral)",
    "🎹 2. Zongora Remix & Kísérletező Labor (50 mű)",
])

# ==============================================================================
# 1. FÜL: KATTINTÓS KOTTARAJZOLÓ ÉLŐ KURZORRAL
# ==============================================================================
with tab1:
    st.header("✏️ Rajzolj a kottára – élőben látod, hol jár az egered!")

    c1, c2, c3 = st.columns(3)
    with c1:
        clef_choice = st.selectbox("Kottakulcs:", ["Violinkulcs (G-kulcs)", "Basszuskulcs (F-kulcs)"])
    with c2:
        rhythm_choice = st.selectbox(
            "Ritmuskocka:",
            ["Negyed (1 ütem)", "Fél (2 ütem)", "Egész (4 ütem)", "Nyolcad (0.5 ütem)", "Triola (0.33 ütem)"]
        )
    with c3:
        wave_choice = st.selectbox("Hangszín:", ["Zongora (lágy)", "Fuvola (tiszta)", "Csembaló / Réz"])

    clef_val = "treble" if clef_choice.startswith("Violinkulcs") else "bass"
    beats_map = {
        "Negyed (1 ütem)": 1.0,
        "Fél (2 ütem)": 2.0,
        "Egész (4 ütem)": 4.0,
        "Nyolcad (0.5 ütem)": 0.5,
        "Triola (0.33 ütem)": 0.33,
    }
    beats_val = beats_map[rhythm_choice]
    wave_val = "triangle" if wave_choice.startswith("Zongora") else ("sine" if wave_choice.startswith("Fuvola") else "sawtooth")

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

        <div id="hover_badge" style="background:#eff6ff;border:1px solid #93c5fd;color:#1e3a8a;padding:8px 16px;border-radius:8px;font-size:15px;font-weight:600;min-width:280px;text-align:center;">
          🎯 Vidd az egeret a kottavonalakra!
        </div>
      </div>

      <svg id="staff_svg" width="100%" height="230" viewBox="0 0 880 230" style="cursor:crosshair;background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;"></svg>

      <div style="margin-top:12px;font-size:14px;color:#475569;">
        <b>Berajzolt kotta:</b> <span id="note_sequence_text" style="color:#0f172a;font-weight:600;">(Kattints a kottára a rajzoláshoz!)</span>
      </div>
    </div>

    <script>
    (function() {{
      const clef = "{clef_val}";
      const currentBeats = {beats_val};
      const waveType = "{wave_val}";

      const svg = document.getElementById("staff_svg");
      const badge = document.getElementById("hover_badge");
      const seqText = document.getElementById("note_sequence_text");
      const NS = "http://w3.org";
      const lineY =;


      const lineY =;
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
      function el(tag, attrs) {{
        const node = document.createElementNS(NS, tag);
        for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
        return node;
      }}

      function midiToFreq(midi) {{
        return 440 * Math.pow(2, (midi - 69) / 12);
      }}

      function playSingleTone(midi, durationSec = 0.35) {{
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        const ctx = new AudioCtx();
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = waveType;
        osc.frequency.setValueAtTime(midiToFreq(midi), ctx.currentTime);
        gain.gain.setValueAtTime(0.001, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.22, ctx.currentTime + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + durationSec);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start();
        osc.stop(ctx.currentTime + durationSec + 0.02);
      }}

      function drawLedgerLines(cx, pos, color = "#334155") {{
        if (pos <= -1.0) {{
          for (let p = -1.0; p >= pos; p -= 1.0) {{
            const ly = bottomLineY - (p * 2 * halfStepPx);
            svg.appendChild(el("line", {{ x1: cx - 18, y1: ly, x2: cx + 18, y2: ly, stroke: color, "stroke-width": 1.8 }}));
          }}
        }}
        if (pos >= 5.0) {{
          for (let p = 5.0; p <= pos; p += 1.0) {{
            const ly = bottomLineY - (p * 2 * halfStepPx);
            svg.appendChild(el("line", {{ x1: cx - 18, y1: ly, x2: cx + 18, y2: ly, stroke: color, "stroke-width": 1.8 }}));
          }}
        }}
      }}

      function drawNoteShape(cx, pos, beats, color, isGhost = false) {{
        const cy = bottomLineY - (pos * 2 * halfStepPx);
        drawLedgerLines(cx, pos, color);

        const isWhole = beats >= 4;
        const isHalf = beats >= 2 && beats < 4;

        svg.appendChild(el("ellipse", {{
          cx: cx, cy: cy, rx: 11, ry: 8,
          fill: isWhole || isHalf ? "#ffffff" : color,
          stroke: color, "stroke-width": 2.4,
          opacity: isGhost ? 0.55 : 1.0
        }}));

        if (!isWhole) {{
          const up = cy >= 101;
          const stemX = up ? cx + 10.2 : cx - 10.2;
          const stemY2 = up ? cy - 42 : cy + 42;
          svg.appendChild(el("line", {{
            x1: stemX, y1: cy, x2: stemX, y2: stemY2,
            stroke: color, "stroke-width": 2.2,
            opacity: isGhost ? 0.55 : 1.0
          }}));
          if (beats <= 0.5) {{
            const flagY = up ? stemY2 + 12 : stemY2 - 12;
            svg.appendChild(el("line", {{
              x1: stemX, y1: stemY2, x2: stemX + 10, y2: flagY,
              stroke: color, "stroke-width": 2.4, opacity: isGhost ? 0.55 : 1.0
            }}));
          }}
        }}
      }}

      function render() {{
        svg.innerHTML = "";
        [65, 83, 101, 119, 137].forEach(y => {{
          svg.appendChild(el("line", {{ x1: 30, y1: y, x2: 850, y2: y, stroke: "#475569", "stroke-width": 1.6 }}));
        }});

        const clefText = el("text", {{
          x: 38, y: clef === "treble" ? 126 : 106,
          "font-size": "62", "font-family": "serif", fill: "#0f172a"
        }});
        clefText.textContent = clef === "treble" ? "𝄞" : "𝄢";
        svg.appendChild(clefText);

        let xCursor = 125;
        notes.forEach((n, idx) => {{
          const isPlaying = idx === playingIndex;
          const noteColor = isPlaying ? "#ea580c" : "#0f172a";

          if (isPlaying) {{
            svg.appendChild(el("rect", {{
              x: xCursor - 22, y: 32, width: 44, height: 155, rx: 8,
              fill: "#ffedd5", opacity: 0.7
            }}));
          }}

          drawNoteShape(xCursor, n.pos, n.beats, noteColor, false);

          const lbl = el("text", {{
            x: xCursor, y: 185, "text-anchor": "middle",
            "font-size": "13", "font-weight": "bold",
            fill: isPlaying ? "#ea580c" : "#1e293b"
          }});
          lbl.textContent = n.short;
          svg.appendChild(lbl);

          const rLbl = el("text", {{
            x: xCursor, y: 204, "text-anchor": "middle",
            "font-size": "11", fill: "#64748b"
          }});
          rLbl.textContent = n.beats === 0.33 ? "triola" : (n.beats + " ü");
          svg.appendChild(rLbl);

          xCursor += 68;
        }});

        if (hoverPos !== null && notes.length < 10 && activeMap[String(hoverPos)]) {{
          drawNoteShape(xCursor, hoverPos, currentBeats, "#2563eb", true);
          const ghostLbl = el("text", {{
            x: xCursor, y: 185, "text-anchor": "middle",
            "font-size": "13", "font-weight": "bold", fill: "#2563eb"
          }});
          ghostLbl.textContent = activeMap[String(hoverPos)].short;
          svg.appendChild(ghostLbl);
        }}

        if (notes.length === 0) {{
          seqText.textContent = "(Még üres – kattints a kottára a rajzoláshoz!)";
        }} else {{
          seqText.textContent = notes.map((n, i) => `${{i+1}}. ${{n.short}} (${{n.beats}}ü)`).join("  →  ");
        }}
      }}

      function getSnappedPosFromEvent(evt) {{
        const rect = svg.getBoundingClientRect();
        const scaleY = 230 / rect.height;
        const svgY = (evt.clientY - rect.top) * scaleY;
        const rawPos = (bottomLineY - svgY) / (2 * halfStepPx);
        const snapped = Math.round(rawPos * 2) / 2;
        if (snapped < -1) return -1;
        if (snapped > 5) return 5;
        return snapped;
      }}

      svg.addEventListener("mousemove", (evt) => {{
        const pos = getSnappedPosFromEvent(evt);
        hoverPos = pos;
        const info = activeMap[String(pos)];
        if (info) {{
          badge.innerHTML = `🎯 Jelenlegi pozíció: <b>${{info.name}}</b>`;
        }}
        render();
      }});

      svg.addEventListener("mouseleave", () => {{
        hoverPos = null;
        badge.innerHTML = "🎯 Vidd az egeret a kottavonalakra!";
        render();
      }});

      svg.addEventListener("click", (evt) => {{
        if (notes.length >= 10) {{
          badge.innerHTML = "⚠️ Maximum 10 hang fér ki egyszerre!";
          return;
        }}
        const pos = getSnappedPosFromEvent(evt);
        const info = activeMap[String(pos)];
        if (info) {{
          notes.push({{ pos: pos, beats: currentBeats, name: info.name, short: info.short, midi: info.midi }});
          playSingleTone(info.midi, 0.35);
          render();
        }}
      }});

      document.getElementById("btn_undo").onclick = () => {{ notes.pop(); playingIndex = -1; render(); }};
      document.getElementById("btn_clear").onclick = () => {{ notes = []; playingIndex = -1; render(); }};

      document.getElementById("btn_play").onclick = () => {{
        if (notes.length === 0) return;
        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        const ctx = new AudioCtx();
        let t = ctx.currentTime + 0.05;
        const beatSec = 0.45;

        notes.forEach((n, idx) => {{
          const dur = Math.max(0.18, n.beats * beatSec - 0.03);
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.type = waveType;
          osc.frequency.setValueAtTime(midiToFreq(n.midi), t);
          gain.gain.setValueAtTime(0.001, t);
          gain.gain.exponentialRampToValueAtTime(0.22, t + 0.02);
          gain.gain.exponentialRampToValueAtTime(0.001, t + dur);
          osc.connect(gain);
          gain.connect(ctx.destination);
          osc.start(t);
          osc.stop(t + dur + 0.02);

          const delayMs = (t - ctx.currentTime) * 1000;
          setTimeout(() => {{ playingIndex = idx; render(); }}, delayMs);
          t += n.beats * beatSec;
        }});

        const endMs = (t - ctx.currentTime) * 1000;
        setTimeout(() => {{ playingIndex = -1; render(); }}, endMs + 50);
      }};

      render();
    }})();
    </script>
    """
components.html(html_editor, height=340)

# ==============================================================================
# 2. FÜL: ZONGORA REMIX & KÍSÉRLETEZŐ LABOR (50 MŰ)
# ==============================================================================
with tab2:
    st.header("🎹 Zongora Remix & Kísérletező Labor (50 mű)")
    st.write("Válassz egy valós zongoraművet az adatbankból, módosítsd a hangjait, ritmusát, **trioláit** vagy **nyújtásait**, és hallgasd meg, hogyan szól az eredetihez képest!")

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

    # Állapotkezelés darabváltáskor
    if "active_piece" not in st.session_state or st.session_state.active_piece != selected_piece_name:
        st.session_state.active_piece = selected_piece_name
        st.session_state.mod_notes = [{"note": n, "beats": float(b)} for n, b in orig_notes]
        st.session_state.mod_tempo = base_tempo

    col_t1, col_t2, col_t3 = st.columns([2, 1, 1])
    with col_t1:
        st.session_state.mod_tempo = st.slider("Tempó (BPM):", min_value=50, max_value=190, value=st.session_state.mod_tempo)
    with col_t2:
        if st.button("🔄 Eredeti darab visszaállítása", use_container_width=True):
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

    # --- KOTTAMEGJELENÍTÉS + EREDETI VS. MÓDOSÍTOTT LEJÁTSZÓ ---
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
      <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-bottom:14px;">
        <button id="play_orig" style="background:#334155;color:white;border:none;padding:10px 18px;border-radius:8px;font-size:15px;font-weight:600;cursor:pointer;">
          🎼 Eredeti darab lejátszása
        </button>
        <button id="play_mod" style="background:#7c3aed;color:white;border:none;padding:10px 18px;border-radius:8px;font-size:15px;font-weight:600;cursor:pointer;">
          ✨ Módosított verzió lejátszása
        </button>
        <span id="lab_status" style="font-size:14px;font-weight:600;color:#475569;">Készen áll a hallgatásra ({tempo_val} BPM)</span>
      </div>

      <svg id="lab_svg" width="100%" height="225" viewBox="0 0 920 225" style="background:#f8fafc;border-radius:10px;border:1px solid #e2e8f0;"></svg>
    </div>

    <script>
    (function() {{
      const origNotes = {orig_json};
      const modNotes = {mod_json};
      const tempo = {tempo_val};

      const svg = document.getElementById("lab_svg");
      const statusEl = document.getElementById("lab_status");
      const NS = "http://w3.org";
      const bottomLineY = 132;
      const halfStepPx = 8.5;

      let activeMode = "mod";
      let activeIdx = -1;

      function el(tag, attrs) {{
        const node = document.createElementNS(NS, tag);
        for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
        return node;
      }}

      function midiToFreq(midi) {{
        return 440 * Math.pow(2, (midi - 69) / 12);
      }}

      function drawLedger(cx, pos, color) {{
        if (pos <= -2.0) {{
          for (let p = -2.0; p >= pos; p -= 1.0) {{
            const ly = bottomLineY - (p * 2 * halfStepPx);
            svg.appendChild(el("line", {{ x1: cx - 15, y1: ly, x2: cx + 15, y2: ly, stroke: color, "stroke-width": 1.6 }}));
          }}
        }}
        if (pos >= 5.0) {{
          for (let p = 5.0; p <= pos; p += 1.0) {{
            const ly = bottomLineY - (p * 2 * halfStepPx);
            svg.appendChild(el("line", {{ x1: cx - 15, y1: ly, x2: cx + 15, y2: ly, stroke: color, "stroke-width": 1.6 }}));
          }}
        }}
      }}

      function renderLab() {{
        svg.innerHTML = "";
        [64, 81, 98, 115, 132].forEach(y => {{
          svg.appendChild(el("line", {{ x1: 25, y1: y, x2: 895, y2: y, stroke: "#475569", "stroke-width": 1.5 }}));
        }});

        const clef = el("text", {{ x: 32, y: 122, "font-size": "58", "font-family": "serif", fill: "#0f172a" }});
        clef.textContent = "𝄞";
        svg.appendChild(clef);

        const list = activeMode === "orig" ? origNotes : modNotes;
        let x = 105;

        list.forEach((n, i) => {{
          const isDiff = (n.note !== origNotes[i].note) || (Math.abs(n.beats - origNotes[i].beats) > 0.02);
          const isPlaying = i === activeIdx;
          const color = isPlaying ? "#ea580c" : (activeMode === "mod" && isDiff ? "#7c3aed" : "#0f172a");
          const cy = bottomLineY - (n.pos * 2 * halfStepPx);

          if (isPlaying) {{
            svg.appendChild(el("rect", {{ x: x - 20, y: 30, width: 40, height: 155, rx: 7, fill: "#ffedd5", opacity: 0.75 }}));
          }}

          drawLedger(x, n.pos, color);
          const hollow = n.beats >= 2.0;
          svg.appendChild(el("ellipse", {{
            cx: x, cy: cy, rx: 9.5, ry: 7,
            fill: hollow ? "#ffffff" : color, stroke: color, "stroke-width": 2.2
          }}));

          if (n.beats < 4.0) {{
            const up = cy >= 98;
            const sx = up ? x + 8.8 : x - 8.8;
            const sy2 = up ? cy - 38 : cy + 38;
            svg.appendChild(el("line", {{ x1: sx, y1: cy, x2: sx, y2: sy2, stroke: color, "stroke-width": 2 }}));
            if (n.beats <= 0.5) {{
              const fy = up ? sy2 + 10 : sy2 - 10;
              svg.appendChild(el("line", {{ x1: sx, y1: sy2, x2: sx + 9, y2: fy, stroke: color, "stroke-width": 2.2 }}));
            }}
          }}

          const lbl = el("text", {{
            x: x, y: 182, "text-anchor": "middle", "font-size": "12", "font-weight": "bold", fill: color
          }});
          lbl.textContent = n.note;
          svg.appendChild(lbl);

          const bLbl = el("text", {{
            x: x, y: 199, "text-anchor": "middle", "font-size": "10.5", fill: "#64748b"
          }});
          bLbl.textContent = n.beats === 0.33 ? "triola" : (n.beats + "ü");
          svg.appendChild(bLbl);

          x += Math.min(82, Math.max(58, 760 / Math.max(list.length, 1)));
        }});
      }}

      function playSequence(mode) {{
        activeMode = mode;
        const list = mode === "orig" ? origNotes : modNotes;
        if (!list.length) return;

        const AudioCtx = window.AudioContext || window.webkitAudioContext;
        const ctx = new AudioCtx();
        const beatSec = 60.0 / tempo;
        let t = ctx.currentTime + 0.06;

        statusEl.textContent = mode === "orig" ? "🎼 Eredeti darab szól..." : "✨ Módosított verzió szól...";

        list.forEach((n, idx) => {{
          const dur = Math.max(0.14, n.beats * beatSec * 0.92);
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          osc.type = "triangle";
          osc.frequency.setValueAtTime(midiToFreq(n.midi), t);
          gain.gain.setValueAtTime(0.001, t);
          gain.gain.exponentialRampToValueAtTime(0.24, t + 0.015);
          gain.gain.exponentialRampToValueAtTime(0.001, t + dur);
          osc.connect(gain);
          gain.connect(ctx.destination);
          osc.start(t);
          osc.stop(t + dur + 0.02);

          const ms = (t - ctx.currentTime) * 1000;
          setTimeout(() => {{ activeIdx = idx; renderLab(); }}, ms);
          t += n.beats * beatSec;
        }});

        const totalMs = (t - ctx.currentTime) * 1000;
        setTimeout(() => {{
          activeIdx = -1;
          statusEl.textContent = "Készen áll a hallgatásra (" + tempo + " BPM)";
          renderLab();
        }}, totalMs + 60);
      }}

      document.getElementById("play_orig").onclick = () => playSequence("orig");
      document.getElementById("play_mod").onclick = () => playSequence("mod");

      renderLab();
    }})();
    </script>
    """
    components.html(html_lab, height=300)
