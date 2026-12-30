# virally-studio

Werkzeuge und Agenten für den Kanal **virally.architecture** (Instagram, YouTube Shorts, TikTok) von Rafael (Architekt).
Sprache für alles Nutzerseitige: Deutsch, klar und knapp.

## Ordner
- `renderer/` – Python-Renderer (PIL + ffmpeg), 1080×1920, 30 fps
  - `make_reel_pick.py` – Pick-one-Reel (Frage, Nummer + Stilname, Schluss-CTA, Bild 1 optional als Clip). Config: `reel.json` (Beispiel `examples/reel_R13.json`).
  - `make_reel_budget.py` – „Same room, 3 budgets“ mit Preisschildern am Möbelstück (Pin → Linie → Karte). Config: `budget.json`.
  - `make_cover_*.py` – Cover in 9:16, Text in der 4:5-Zone (Profilraster).
  - `make_reel_v6_legacy.py` – alter Renderer (Great Vibes/Cormorant), nur noch für festliche Themen.
- `fonts/` – Inter (SIL Open Font License), Standard-Schrift ab R12.
- `agents/` – Prompts der Agenten (Trend-Scout, Skript, Auswertung).
- `docs/` – Regeln, Analysen, Formate.

## Feste Leitplanken
- Kein Text im KI-Bild; Texte werden im Renderer eingeblendet.
- Keine echten Marken, Logos, Produktnamen, Architekten, Designer oder Personen in Prompts; keine erkennbaren realen Gebäude.
- Film-/Serienwelten nur als frei gestalteter Stil („inspiriert von“): keine Figuren, Logos, Titel im Bild, keine nachgebauten Sets.
- KI-Inhalte auf jeder Plattform kennzeichnen. Keine gekauften Interaktionen.
- Credits (ElevenLabs) vor teuren Schritten nennen; Seedream 5.5 immer mit `aspect_ratio: "9:16"`.

## Abhängigkeiten
`pip install pillow numpy` und `ffmpeg` im PATH.
