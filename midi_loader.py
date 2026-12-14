# midi_loader.py - Külső .mid fájlok beolvasása és kottává alakítása
import io
import mido

MIDI_TO_NOTE_NAME = {
    48: "C3", 49: "C#3", 50: "D3", 51: "Eb3", 52: "E3", 53: "F3", 54: "F#3", 55: "G3", 56: "Ab3", 57: "A3", 58: "Bb3", 59: "H3",
    60: "C4", 61: "C#4", 62: "D4", 63: "Eb4", 64: "E4", 65: "F4", 66: "F#4", 67: "G4", 68: "Ab4", 69: "A4", 70: "Bb4", 71: "H4",
    72: "C5", 73: "C#5", 74: "D5", 75: "Eb5", 76: "E5", 77: "F5", 78: "F#5", 79: "G5", 80: "G#5", 81: "A5", 82: "Bb5", 83: "H5",
    84: "C6", 85: "C#6", 86: "D6", 87: "D#6"
}

def midi_num_to_name(midi_num: int) -> str:
    # Oktáv-eltolás, ha túl mély vagy túl magas a hang
    while midi_num < 48:
        midi_num += 12
    while midi_num > 87:
        midi_num -= 12
    return MIDI_TO_NOTE_NAME.get(midi_num, "C4")

def snap_beats(raw_beats: float) -> float:
    # A legközelebbi zenei ritmusértékre kerekítés
    allowed = [0.25, 0.33, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0]
    return min(allowed, key=lambda x: abs(x - raw_beats))

def parse_midi_bytes(file_bytes: bytes):
    mid = mido.MidiFile(file=io.BytesIO(file_bytes))
    tpb = mid.ticks_per_beat or 480
    bpm = 120

    # Tempó keresése
    for track in mid.tracks:
        for msg in track:
            if msg.type == "set_tempo":
                bpm = int(round(mido.tempo2bpm(msg.tempo)))
                break

    # Leggazdagabb dallamsáv kiválasztása (általában a jobb kéz / főtéma)
    best_notes = []
    for track in mid.tracks:
        abs_ticks = 0
        active = {}
        extracted = []
        for msg in track:
            abs_ticks += msg.time
            if msg.type == "note_on" and msg.velocity > 0:
                # Ha egyszerre több hang szól (akkord), a legmagasabb dallamhangot tartjuk meg
                active[msg.note] = abs_ticks
            elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
                if msg.note in active:
                    start_t = active.pop(msg.note)
                    dur_beats = (abs_ticks - start_t) / float(tpb)
                    if dur_beats >= 0.15:
                        extracted.append((start_t, msg.note, snap_beats(dur_beats)))
        if len(extracted) > len(best_notes):
            best_notes = extracted

    # Időrendbe rendezés és azonos idejű akkordoknál a felső dallamhang kiválasztása
    best_notes.sort(key=lambda x: (x[0], -x[1]))
    melody = []
    last_start = -1
    for start_t, note_num, beats in best_notes:
        if start_t - last_start < (tpb * 0.15) and last_start != -1:
            continue
        melody.append((midi_num_to_name(note_num), beats))
        last_start = start_t

    return bpm, melody
