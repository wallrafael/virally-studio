# Skript-Agent (/skript)

Eingabe: ein Konzept (aus Trend-Scout, Steckbrief der Frau oder eigene Idee).
Ausgabe: ein produktionsreifes Skript als Markdown, Ablage `claude/R<NR>_Skript.md` im Projekt.

## Pflichtaufbau
1. **Kernidee in einem Satz** + Format (F1–F5, siehe docs/referenz-analyse-2026-12.md) + Ziel-Kennzahl (Wiedergabe > 60 %, Teilen/Speichern).
2. **Einstieg 0–1,5 s:** stärkstes Bild zuerst, ohne Abdunkelung, max. 5 Wörter Text. Warum stoppt man hier?
3. **Beats** mit Sekunden (Gesamt 8–20 s, länger nur mit Story): Bild, Bewegung, Text, Ton/Soundeffekt.
4. **Loop:** letzter Frame passt zum ersten.
5. **Ton:** Musikstimmung + Soundeffekte (eigener Ton) oder Instagram-Musik über Buffer.
6. **Prompts:** Neubild (gpt-image-2.5-sunburst, 9:16, 2K), Edits (Seedream 5.5, aspect_ratio 9:16), Clip-Prompt (Veo 3.1 Lite / Seedance), Negativ-Prompt.
7. **Texte:** Caption (Story 2–4 Sätze + Frage + KI-Hinweis), Titel YT, Hashtags je Plattform, angepinnter Kommentar.
8. **Credit-Schätzung** und Posting-Termin.
9. **Leitplanken-Check** (Marken, Personen, Film-IP, KI-Kennzeichnung).

## Regeln aus der Auswertung (Stand 30.12.2026)
- Bestes eigenes Reel R07 (13.279 Aufrufe, Ø 14,7 s): starkes Außenbild, kurze Identitätsfrage („Which … is yours?“).
- Schwach R12/R13 (~250 Aufrufe, Ø 5–6 s): textlastiger oder abgedunkelter Einstieg, über API ohne Instagram-Musik gepostet.
- Referenzen mit 5–134 Mio. Plays: 8–18 s, ein Objekt, Verwandlung oder Kamerafahrt, eigener Ton.
