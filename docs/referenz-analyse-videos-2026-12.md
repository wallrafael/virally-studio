# Video-Auswertung der 13 Referenz-Reels (31.12.2026)

Methode: Szenenwechsel-Erkennung (ffmpeg), Lautheit (EBU R128), Kontaktbögen mit 12–18 Einzelbildern je Reel (`tools/analyze_reel.py`), plus Metadaten (Aufrufe, Likes, Kommentare, Caption). Alle Videos 720×1280, Ton normiert auf ca. −14 LUFS (Instagram-Standard).

## Einzelauswertung

| # | Reel | Plays | Länge | Aufbau | Schnitte | Text im Video | Kamera | Stärke |
|---|---|---|---|---|---|---|---|---|
| 1 | furkanozler · Vorher/Nachher Küche | 134 Mio. | 8,6 s | POV-Hand zeigt in den Raum; 4 Bauphasen im gleichen Blickwinkel: Fliesen alt → Schutt → Estrich → Rohbau-Küche → fertige Küche | 4 harte Schnitte im Takt | keiner | Handy, Ich-Perspektive, fester Blick | Echtheit, gleicher Blickwinkel, Fortschritt in 8 s |
| 2 | mochidaily · Ruine → Zuhause (KI) | 72 Mio. | 44 s | Eine durchgehende Zeitraffer-Szene: verwüstetes Zimmer → ausräumen → Wände → Boden → Möbel → Paar zieht ein | 1 | keiner | statisch, ein Blickwinkel | Geschichte + Befriedigung (Aufräumen), Ende mit Menschen |
| 3 | ucsan_metal · Stahltreppe | 61 Mio. | 16 s | Wechsel alle 2,0 s zwischen Rohbau-Stahlgerüst und fertiger Treppe, Detail-Zoom am Ende | 7 (exakt alle 2 s) | keiner | Handy, Schwenk | Kontrast Rohbau ↔ Design, Rhythmus |
| 4 | egb.content · Grundstück → Villa (KI) | 24 Mio. | 53 s | Skizze auf Tablet im Feld → leeres Grundstück → Baugrube → Rohbau → Villa → Garten → Nacht mit Menschen | 0 (eine Fahrt, weiche Übergänge) | nur Logo am Ende | ein fester Blick, langsamer Zeitraffer | „Vision wird Realität“, ein Kamerablick über alle Phasen |
| 5 | wayup_media · Baustelle → Luxusvilla | 22,8 Mio. | 18 s | Person auf Baustelle → (Übergang durch Hocke/Drehen) → fertige Villa bei Nacht, Drohne über Pool und Sportplatz | 5 | keiner | Handy + Drohne | Übergangstrick (Match-Cut), Lebensstil |
| 6 | hafezi.architects · Französische Villa (KI) | 21,6 Mio. | 14 s | Außen mit Rosen im Vordergrund → 8 Innenräume → Außen mit Pool | ca. 12 (1–1,2 s) | „AM I DREAMING?“ / „I AM LIVING IN MY DREAM.“ (kleine Serifen-Großbuchstaben) | sanfte Fahrten | Traum-Erzählung in 2 Sätzen, Tempo |
| 7 | sunt_mrr · Schwarze Villa Hawaii (KI) | 20,1 Mio. | 30 s | Villa an Klippe → Helikopter → Schlafzimmer, Bad, Wohnen, Büro, Essen, Küche, Pool, Fitness, Bibliothek → Rückkehr zur Klippe (Loop) | 14 (alle ca. 1,9 s) | „the privacy I want:“ (klein) | langsame Fahrten | Fantasie „mein Rückzugsort“, Loop |
| 8 | hafezi.architects · Japanische Villa (KI) | 16,5 Mio. | 12 s | Insel-Villa → Innenräume → Pool | ca. 12 | „AM I DREAMING?“ → „NO.“ → „I AM LIVING IN MY DREAM.“ | sanfte Fahrten | Dialog-Text als Spannungsbogen |
| 9 | aekarchitects · Restaurierung | 13,6 Mio. | 7,8 s | Drohne: Ruine im Wald „Before“ → saniert „After“ → näher → Garten-Detail | 3 | „Before“ / „After“ (Schreibschrift, klein) | Drohne, Zoom | 8 s, ein klarer Wow-Moment |
| 10 | maisonbalinteriors · Rohbau → Wohnraum | 12,0 Mio. | 7,7 s | Gleicher Blickwinkel: Holzständerwerk „Before“ → fertiger Lehm-Wohnraum „After“ | 1 | „Before“ / „After“ | fest | 1 Schnitt bei 2,5 s, maximaler Kontrast |
| 11 | ksvizai · „My dream“ (KI) | 9,0 Mio. | 9 s | Eine Drohnen-Einstellung auf ein Landhaus in der Dämmerung | 0 | „My dream“ | sehr langsame Fahrt | Ruhe, Wunschdenken, Loop |
| 12 | vegartatelier · Brutalismus Georgien (KI) | 5,0 Mio. | 12,7 s | Villa an Klippe (2 Perspektiven) → Pool → Eingang → Wohnen → Küche → Schlafen → Pool → Nacht | 8 (ca. 1 s) | „GEORGIA“ (gesperrte Versalien, mittig, dauerhaft) | langsame Fahrten | Ort als Marke, Nebel und Beton |
| 13 | grams.grams · Detail Regenrinne (DE) | 2,1 Mio. | 13,4 s | Eine Einstellung: echtes Foto der Holzfassade mit Stehfalzdach, oben die 2D-Detailzeichnung mit Beschriftung | 0 | Detailzeichnung mit 3 Beschriftungen | statisch (Zug fährt im Hintergrund) | Fachwissen + echtes Foto, keine Animation nötig |

## Erkenntnisse

1. **Verwandlung schlägt Auswahl.** 7 von 13 zeigen Vorher → Nachher oder Bauphasen, immer im **gleichen Blickwinkel**. Unser Pick-one-Format (6 Varianten) kommt in keinem Top-Reel vor.
2. **Zwei Tempi funktionieren:**
   - **Schnell im Takt:** Schnitte alle 1–2 s, exakt auf den Beat (Treppe: alle 2,0 s; Hawaii-Villa: alle 1,9 s).
   - **Eine Einstellung:** 0–1 Schnitt, langsamer Zeitraffer oder ruhige Fahrt (44–53 s bei Story, 7–9 s bei Stimmung).
3. **Kurze Wow-Reels:** 5 von 13 sind unter 10 s. Längere tragen nur mit echter Geschichte (Ruine → Einzug).
4. **Wenig, leiser Text:** max. 1–3 kurze Zeilen, oft klein und edel (Serifen-Versalien), mittig. Oft gar kein Text. Texte erzählen einen Mini-Dialog („Am I dreaming?“ → „No.“ → „I am living in my dream.“).
5. **Erster Frame = stärkstes Bild:** Villa an der Klippe, Ruine im Wald, chaotischer Raum. Kein Titelbild, keine Abdunkelung.
6. **Loop:** Ende springt sichtbar zurück zum Anfangsbild (Hawaii-Villa, Japan-Villa).
7. **Ton:** fast immer eigener Ton (Musik mit Spannungsaufbau), keine Sprecherstimme bei den KI-Reels. Lautheit −14 LUFS.
8. **Menschen am Ende** (Ruine → Einzug, egb.content) erhöhen die emotionale Wirkung. Für uns: nur KI-Figuren ohne erkennbare echte Personen, klein im Bild.
9. **Fachcontent geht auch statisch:** Regenrinnen-Detail = Foto + Zeichnung, ohne Animation, 2,1 Mio.

## Folgen für virally.architecture

| Bisher | Neu |
|---|---|
| 4–7 Varianten zur Auswahl | 1 Objekt, 1 Verwandlung oder 1 Fahrt |
| 18,5 s fest | 8–15 s Standard, 30–50 s nur mit Story |
| Frage groß, Abdunkelung | stärkstes Bild zuerst, Text klein und edel, max. 3 Zeilen |
| Bild-Edits mit leichtem Zoom | Clips im gleichen Blickwinkel (Vorher/Nachher) oder ein langer Zeitraffer-Clip |
| Musik ohne Takt-Schnitt | Schnitte auf den Beat (1–2 s) |
| Abstimmung „Comment 1–6“ | Frage in der Caption, im Video Mini-Dialog oder „Would you live here?“ |

## Formatbibliothek (abgeleitet)
- **F1 Same-Angle-Verwandlung** (8–12 s): 3–5 Phasen im gleichen Blickwinkel, Schnitte im Takt (Vorbild 1, 3, 10).
- **F2 Grundstück → Traumhaus** (20–45 s): ein fester Blick, Zeitraffer der Bauphasen, Ende bei Nacht mit Licht (Vorbild 4, 2).
- **F3 Detail erklärt** (10–15 s): echtes/KI-Foto + eigene 2D-Zeichnung mit Beschriftung, optional Linien bauen sich auf (Vorbild 13).
- **F4 Traumhaus-Tour** (12–30 s): Außen → 6–10 Räume im Takt → Außen (Loop), Mini-Dialog-Text (Vorbild 6, 7, 8, 12).
- **F5 Ruine → Paradies** (8 s): Drohne Before/After (Vorbild 9).
