# piano_db.py - 50 híres zongoramű dallam-adatbankja (Kezdő, Haladó, Mester)
# Formátum: ("Hangnév", ütemhossz) -> pl. 1 = negyed, 0.5 = nyolcad, 2 = fél, 0.33 = triola

PIANO_PIECES = {
    # --- KEZDŐ SZINT (1-18) ---
    "01. Beethoven: Örömóda (Kezdő)": {
        "level": "Kezdő", "tempo": 120,
        "notes": tuple((("E4", 1), ("E4", 1), ("F4", 1), ("G4", 1), ("G4", 1), ("F4", 1), ("E4", 1), ("D4", 1)))
    },
    "02. Beethoven: Für Elise - főtéma (Kezdő)": {
        "level": "Kezdő", "tempo": 130,
        "notes": tuple((("E5", 0.5), ("D#5", 0.5), ("E5", 0.5), ("D#5", 0.5), ("E5", 0.5), ("H4", 0.5), ("D5", 0.5), ("C5", 0.5), ("A4", 2)))
    },
    "03. Mozart: Kis éji zene (Kezdő)": {
        "level": "Kezdő", "tempo": 135,
        "notes": tuple((("G4", 1.5), ("D4", 0.5), ("G4", 1.5), ("D4", 0.5), ("G4", 0.5), ("D4", 0.5), ("G4", 0.5), ("H4", 0.5), ("D5", 2)))
    },
    "04. Bach: Menüett G-dúrban (Kezdő)": {
        "level": "Kezdő", "tempo": 115,
        "notes": tuple((("D5", 1), ("G4", 0.5), ("A4", 0.5), ("H4", 0.5), ("C5", 0.5), ("D5", 1), ("G4", 1), ("G4", 1)))
    },
    "05. Brahms: Bölcsődal (Kezdő)": {
        "level": "Kezdő", "tempo": 95,
        "notes": tuple((("E4", 0.5), ("E4", 0.5), ("G4", 1.5), ("E4", 0.5), ("E4", 1), ("G4", 2), ("E4", 0.5), ("G4", 0.5), ("C5", 1)))
    },
    "06. Dvořák: IX. Szimfónia - Új világ (Kezdő)": {
        "level": "Kezdő", "tempo": 90,
        "notes": tuple((("E4", 1.5), ("G4", 0.5), ("G4", 2), ("E4", 1.5), ("D4", 0.5), ("C4", 2)))
    },
    "07. Beethoven: V. Szimfónia - Sors (Kezdő)": {
        "level": "Kezdő", "tempo": 115,
        "notes": tuple((("G4", 0.5), ("G4", 0.5), ("G4", 0.5), ("Eb4", 2.5), ("F4", 0.5), ("F4", 0.5), ("F4", 0.5), ("D4", 2.5)))
    },
    "08. Csajkovszkij: Hattyúk tava (Kezdő)": {
        "level": "Kezdő", "tempo": 100,
        "notes": tuple((("F#4", 2), ("H3", 0.5), ("C#4", 0.5), ("D4", 0.5), ("E4", 0.5), ("F#4", 1.5), ("D4", 0.5), ("F#4", 2)))
    },
    "09. Grieg: Peer Gynt - Reggeli hangulat (Kezdő)": {
        "level": "Kezdő", "tempo": 105,
        "notes": tuple((("G4", 0.5), ("E4", 0.5), ("D4", 0.5), ("C4", 0.5), ("D4", 0.5), ("E4", 0.5), ("G4", 0.5), ("E4", 0.5), ("D4", 0.5), ("C4", 1.5)))
    },
    "10. Pachelbel: Kánon D-dúrban (Kezdő)": {
        "level": "Kezdő", "tempo": 90,
        "notes": tuple((("F#4", 1), ("E4", 1), ("D4", 1), ("C#4", 1), ("H3", 1), ("A3", 1), ("H3", 1), ("C#4", 1)))
    },
    "11. Mozart: Ah! vous dirai-je, maman (Kezdő)": {
        "level": "Kezdő", "tempo": 115,
        "notes": tuple((("C4", 1), ("C4", 1), ("G4", 1), ("G4", 1), ("A4", 1), ("A4", 1), ("G4", 2)))
    },
    "12. Saint-Saëns: Az állatok farsangja - A hattyú (Kezdő)": {
        "level": "Kezdő", "tempo": 85,
        "notes": tuple((("G4", 2), ("F#4", 1), ("H3", 1), ("E4", 1), ("D4", 1), ("G3", 2), ("C4", 2)))
    },
    "13. Händel: Örvendj világ (Kezdő)": {
        "level": "Kezdő", "tempo": 115,
        "notes": tuple((("C5", 1.5), ("H4", 0.5), ("A4", 0.5), ("G4", 1.5), ("F4", 0.5), ("E4", 1), ("D4", 1), ("C4", 2)))
    },
    "14. Népdal: Tavaszi szél vizet áraszt (Kezdő)": {
        "level": "Kezdő", "tempo": 110,
        "notes": tuple((("C4", 1), ("E4", 1), ("G4", 2), ("G4", 1), ("A4", 1), ("G4", 2)))
    },
    "15. Schumann: Vidám földműves (Kezdő)": {
        "level": "Kezdő", "tempo": 120,
        "notes": tuple((("C4", 0.5), ("F4", 1), ("A4", 0.5), ("C5", 1.5), ("A4", 0.5), ("F4", 1), ("G4", 0.5), ("A4", 1)))
    },
    "16. Vivaldi: Négy évszak - Tavasz (Kezdő)": {
        "level": "Kezdő", "tempo": 125,
        "notes": tuple((("E4", 1), ("G#4", 1), ("G#4", 1), ("G#4", 1), ("F#4", 0.5), ("E4", 0.5), ("H4", 2)))
    },
    "17. Beethoven: Török induló - Athén romjai (Kezdő)": {
        "level": "Kezdő", "tempo": 120,
        "notes": tuple((("E4", 0.5), ("D#4", 0.5), ("E4", 0.5), ("C4", 0.5), ("A3", 1), ("C4", 1), ("E4", 1), ("A4", 1)))
    },
    "18. Haydn: Meglepetés szimfónia (Kezdő)": {
        "level": "Kezdő", "tempo": 110,
        "notes": tuple((("C4", 0.5), ("C4", 0.5), ("E4", 0.5), ("E4", 0.5), ("G4", 0.5), ("G4", 0.5), ("E4", 1), ("F4", 0.5), ("F4", 0.5), ("D4", 1)))
    },

    # --- HALADÓ SZINT (19-25) ---
    "19. Chopin: Esz-dúr Nocturne Op. 9 No. 2 (Haladó)": {
        "level": "Haladó", "tempo": 80,
        "notes": tuple((("Bb3", 0.5), ("G4", 1.5), ("F4", 0.5), ("G4", 0.5), ("F4", 0.5), ("Eb4", 1.5), ("Bb3", 0.5), ("G4", 2)))
    },
    "20. Satie: Gymnopédie No. 1 (Haladó)": {
        "level": "Haladó", "tempo": 75,
        "notes": tuple((("F#4", 1), ("A4", 1), ("G4", 1), ("F#4", 1), ("C#4", 1), ("H3", 1), ("C#4", 1), ("D4", 1), ("A3", 3)))
    },
    "21. Debussy: Clair de Lune (Haladó)": {
        "level": "Haladó", "tempo": 75,
        "notes": tuple((("F5", 1.5), ("D5", 1.5), ("C5", 0.5), ("D5", 0.5), ("C5", 2), ("Bb4", 0.5), ("C5", 0.5), ("Bb4", 2)))
    },
    "22. Bach: C-dúr Prelúdium BWV 846 (Haladó)": {
        "level": "Haladó", "tempo": 110,
        "notes": tuple((("C4", 0.5), ("E4", 0.5), ("G4", 0.5), ("C5", 0.5), ("E5", 0.5), ("G4", 0.5), ("C5", 0.5), ("E5", 0.5)))
    },
    "23. Beethoven: Holdfény szonáta - 1. tétel (Haladó)": {
        "level": "Haladó", "tempo": 75,
        "notes": tuple((("G#3", 0.33), ("C#4", 0.33), ("E4", 0.33), ("G#3", 0.33), ("C#4", 0.33), ("E4", 0.33), ("G#4", 1.5), ("G#4", 0.5), ("G#4", 2)))
    },
    "24. Mozart: Török induló - Alla Turca (Haladó)": {
        "level": "Haladó", "tempo": 135,
        "notes": tuple((("H4", 0.5), ("A4", 0.5), ("G#4", 0.5), ("A4", 0.5), ("C5", 1.5), ("D5", 0.5), ("C5", 0.5), ("H4", 0.5), ("C5", 0.5), ("E5", 1.5)))
    },
    "25. Liszt: Szerelmi álmok No. 3 (Haladó)": {
        "level": "Haladó", "tempo": 85,
        "notes": tuple((("C4", 1), ("A4", 2), ("G4", 0.5), ("F4", 0.5), ("G4", 1.5), ("F4", 0.5), ("E4", 2)))
    },
    "26. Chopin: Esőcsepp prelűd Op. 28 No. 15 (Haladó)": {
        "level": "Haladó", "tempo": 85,
        "notes": tuple((("F4", 1.5), ("D4", 0.5), ("Eb4", 0.5), ("F4", 0.5), ("G4", 1), ("F4", 1), ("Eb4", 1)))
    },
    "27. Schumann: Álmodozás - Träumerei (Haladó)": {
        "level": "Haladó", "tempo": 80,
        "notes": tuple((("C4", 1), ("F4", 2), ("E4", 0.5), ("F4", 0.5), ("A4", 0.5), ("C5", 0.5), ("F5", 2)))
    },
    "28. Bartók: Este a székelyeknél (Haladó)": {
        "level": "Haladó", "tempo": 90,
        "notes": tuple((("E4", 0.5), ("G4", 1.5), ("A4", 0.5), ("G4", 1.5), ("E4", 0.5), ("D4", 1.5), ("C4", 2)))
    },
    "29. Kodály: Háry János - Intermezzo (Haladó)": {
        "level": "Haladó", "tempo": 105,
        "notes": tuple((("A4", 1), ("E4", 0.5), ("F4", 0.5), ("G4", 1), ("E4", 1), ("D4", 0.5), ("C4", 0.5), ("H3", 2)))
    },
    "30. Scott Joplin: The Entertainer (Haladó)": {
        "level": "Haladó", "tempo": 125,
        "notes": tuple((("D4", 0.5), ("D#4", 0.5), ("E4", 0.5), ("C5", 1), ("E4", 0.5), ("C5", 1), ("E4", 0.5), ("C5", 2)))
    },
    "31. Csajkovszkij: Cukortündér tánca (Haladó)": {
        "level": "Haladó", "tempo": 115,
        "notes": tuple((("G4", 0.5), ("E4", 0.5), ("G4", 1), ("F#4", 1), ("D#4", 1), ("E4", 1), ("D4", 0.5), ("D4", 0.5), ("D4", 1)))
    },
    "32. Grieg: A hegyi király csarnokában (Haladó)": {
        "level": "Haladó", "tempo": 130,
        "notes": tuple((("H3", 0.5), ("C#4", 0.5), ("D4", 0.5), ("E4", 0.5), ("F#4", 0.5), ("D4", 0.5), ("F#4", 1), ("F4", 0.5), ("C#4", 0.5), ("F4", 1)))
    },
    "33. Mendelssohn: Nászinduló (Haladó)": {
        "level": "Haladó", "tempo": 125,
        "notes": tuple((("C4", 0.33), ("C4", 0.33), ("C4", 0.33), ("F4", 2), ("G4", 1.5), ("G4", 0.5), ("A4", 2)))
    },
    "34. Bizet: Carmen - Habanera (Haladó)": {
        "level": "Haladó", "tempo": 110,
        "notes": tuple((("D5", 1), ("C#5", 1), ("C5", 0.5), ("H4", 0.5), ("Bb4", 0.5), ("A4", 0.5), ("G#4", 1), ("G4", 1), ("F#4", 2)))
    },
    "35. Schubert: Pisztráng-ötös (Haladó)": {
        "level": "Haladó", "tempo": 120,
        "notes": tuple((("A3", 0.5), ("D4", 0.5), ("D4", 0.5), ("F#4", 0.5), ("F#4", 0.5), ("D4", 1.5), ("A3", 1), ("A3", 1)))
    },
    "36. Brahms: Magyar tánc No. 5 (Haladó)": {
        "level": "Haladó", "tempo": 125,
        "notes": tuple((("F#4", 1.5), ("H4", 0.5), ("D5", 1.5), ("H4", 0.5), ("A#4", 0.5), ("H4", 0.5), ("C#5", 0.5), ("H4", 0.5), ("A4", 2)))
    },

    # --- MESTER SZINT (37-50) ---
    "37. Chopin: Fantaisie-Impromptu (Mester)": {
        "level": "Mester", "tempo": 150,
        "notes": tuple((("G#4", 0.5), ("A4", 0.5), ("G#4", 0.5), ("F#4", 0.5), ("G#4", 0.5), ("C#5", 0.5), ("E5", 0.5), ("D#5", 0.5), ("C#5", 1)))
    },
    "38. Liszt: Magyar rapszódia No. 2 - Friss (Mester)": {
        "level": "Mester", "tempo": 145,
        "notes": tuple((("F#4", 0.5), ("E4", 0.5), ("F#4", 0.5), ("G#4", 0.5), ("A4", 0.5), ("G#4", 0.5), ("A4", 0.5), ("H4", 0.5), ("C#5", 1)))
    },
    "39. Rachmaninoff: cisz-moll Prelűd Op. 3 No. 2 (Mester)": {
        "level": "Mester", "tempo": 80,
        "notes": tuple((("A3", 1), ("G#3", 1), ("C#3", 3), ("E4", 0.5), ("D#4", 0.5), ("C#4", 1.5), ("H3", 0.5), ("C#4", 2)))
    },
    "40. Beethoven: Pathetique szonáta - 2. tétel (Mester)": {
        "level": "Mester", "tempo": 80,
        "notes": tuple((("C4", 2), ("Bb3", 1), ("Eb4", 1.5), ("D4", 0.5), ("Eb4", 0.5), ("G4", 0.5), ("F4", 1), ("Eb4", 1)))
    },
    "41. Bach: d-moll Toccata és Fúga (Mester)": {
        "level": "Mester", "tempo": 120,
        "notes": tuple((("A4", 0.33), ("G4", 0.33), ("A4", 2), ("G4", 0.5), ("F4", 0.5), ("E4", 0.5), ("D4", 0.5), ("C#4", 1), ("D4", 2)))
    },
    "42. Chopin: Forradalmi etűd Op. 10 No. 12 (Mester)": {
        "level": "Mester", "tempo": 140,
        "notes": tuple((("G4", 1.5), ("G4", 0.5), ("C5", 2), ("D5", 1.5), ("Eb5", 0.5), ("D5", 1), ("C5", 1)))
    },
    "43. Debussy: Arabesque No. 1 (Mester)": {
        "level": "Mester", "tempo": 110,
        "notes": tuple((("C#4", 0.33), ("E4", 0.33), ("A4", 0.33), ("C#5", 0.33), ("E5", 0.33), ("C#5", 0.33), ("H4", 1), ("A4", 1)))
    },
    "44. Prokofjev: Rómeó és Júlia - Lovagok tánca (Mester)": {
        "level": "Mester", "tempo": 100,
        "notes": tuple((("E4", 1.5), ("G4", 0.5), ("H4", 1.5), ("G4", 0.5), ("E4", 1.5), ("C5", 0.5), ("H4", 2)))
    },
    "45. Muszorgszkij: Egy kiállítás képei - Séta (Mester)": {
        "level": "Mester", "tempo": 105,
        "notes": tuple((("G4", 1), ("F4", 1), ("Bb4", 1), ("C5", 0.5), ("F5", 0.5), ("D5", 1), ("Bb4", 1), ("C5", 1), ("F5", 1)))
    },
    "46. Rimszkij-Korszakov: A dongó (Mester)": {
        "level": "Mester", "tempo": 160,
        "notes": tuple((("E5", 0.25), ("Eb5", 0.25), ("D5", 0.25), ("C#5", 0.25), ("C5", 0.25), ("H4", 0.25), ("Bb4", 0.25), ("A4", 0.25), ("G#4", 1)))
    },
    "47. Bartók: Allegro Barbaro (Mester)": {
        "level": "Mester", "tempo": 145,
        "notes": tuple((("F#4", 0.5), ("F#4", 0.5), ("A4", 0.5), ("F#4", 0.5), ("G#4", 0.5), ("F#4", 0.5), ("E4", 1), ("F#4", 1)))
    },
    "48. Liszt: La Campanella (Mester)": {
        "level": "Mester", "tempo": 135,
        "notes": tuple((("D#5", 0.5), ("D#6", 0.5), ("D#5", 0.5), ("C#6", 0.5), ("D#5", 0.5), ("H5", 0.5), ("D#5", 0.5), ("A5", 0.5), ("D#5", 1)))
    },
    "49. Chopin: g-moll Ballada Op. 23 (Mester)": {
        "level": "Mester", "tempo": 85,
        "notes": tuple((("D4", 1.5), ("G4", 0.5), ("Bb4", 1.5), ("A4", 0.5), ("G4", 1), ("F#4", 1), ("G4", 2)))
    },
    "50. Mozart: d-moll Fantázia K. 397 (Mester)": {
        "level": "Mester", "tempo": 95,
        "notes": tuple((("D4", 0.33), ("F4", 0.33), ("A4", 0.33), ("D5", 0.33), ("F5", 0.33), ("D5", 0.33), ("C#5", 1.5), ("D5", 1.5)))
    },
}
