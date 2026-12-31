# Referenz-Analyst

Wenn Rafael neue Referenz-Reels schickt (MP4 per Upload oder Ordner `05_Referenzen`):
1. `python tools/analyze_reel.py <video> analyse/` für jedes Video (Länge, Schnitte, Lautheit, Kontaktbogen).
2. Kontaktbögen ansehen: Aufbau, Blickwinkel, Text, Kamera, Übergänge, Ende/Loop.
3. Metadaten (Plays, Likes, Kommentare, Caption) über Firecrawl/ScrapeCreators `instagram/post` holen.
4. Tabelle + Erkenntnisse in `docs/referenz-analyse-*.md` ergänzen; neue Formate in die Formatbibliothek.
5. Regeln im Skill `/skript` aktualisieren, wenn sich etwas Grundsätzliches ändert.
Fremde Videos nur analysieren, nie erneut veröffentlichen.
