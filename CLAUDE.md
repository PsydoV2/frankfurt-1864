# Frankfurt 1864

Begehbares Frankfurt, Stichzeit Sommer 1864. Übersicht, Quellen und Etappen: README.md.

## Festlegungen
- Aussehen nur nach Quellen von 1858 bis August 1867 (danach Dombrand). Der Plan 1:250 (1870–79) liefert nur Maße. Später Gebautes weglassen.
- Koordinaten: Meter, Domturm = (0,0), Ost und Nord positiv. Im Browser x = Ost, y = Höhe, z = -Nord.
- Belegtes und Geschätztes trennen: `data/haeuser.txt` = Grundriss belegt, `data/umgebung.txt` = geschätzt.
- Normalfall: Ein Haus ist eine Datenzeile, das Aussehen kommt aus Regeln in `tools/bauen.py`.
- Häuser in Endqualität stehen einzeln in `tools/ostzeile.py` (Maße in Metern, Quelle im Kommentar) und nutzen den Baukasten `tools/detail.py`. Ihre Adressen in `ADR` nehmen sie aus dem Regelbau heraus. Neue Häuser so bauen: Maße aus dem Bild ablesen, `koerper()` für Geschosse, dann Zierteile.
- Durchsichtiges Glas (`scheibe`) braucht dahinter einen `raum()`, sonst sieht man durchs Haus.
- Fotos von 1870 gelten für die Ostzeile als Beleg für 1864, Abweichungen in README vermerken.

## Ablauf
- `tools/georef.py mosaic E0 E1 N0 N1 [px_je_m]` → `cache/view.jpg`, Plan mit 10-m-Raster zum Ablesen. Blätter in `data/sheets.json`.
- `tools/daten.py` legt die Grundrisse über den Plan (`cache/check.jpg`) und meldet Überschneidungen.
- `tools/bauen.py` erzeugt die Stadt, `tools/licht.py` rechnet Himmelslicht je Eckpunkt vor. Die Sonne kommt live dazu; ihr Stand steht in `licht.py` und `web/src/main.js` und muss gleich sein.
- `sh tools/alles.sh` baut alles (ca. 1,5 min). Nur Form prüfen: `bauen.py --ohne-licht`.
- Nur `web/src` geändert: kein Neubau nötig.

## Prüfen
- `cd web && npm test`: Laufwege und Kollision.
- `npm run build && npm run preview`, dann `npm run bilder -- 0,3` (Nahansichten der Ostzeile: 6–12, freier Standort: `Ost:Nord:Richtung:Neigung`) und `python tools/bogen.py` → ein kleines Übersichtsbild `cache/alle.jpg`. Sparsam: nur die betroffenen Kameras ansehen.
