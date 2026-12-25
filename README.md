# Frankfurt 1864

Das alte Frankfurt am Main im Maßstab 1:1, zu Fuß begehbar im Browser. Dargestellt ist der **Sommer 1864**.

**Stand:** Etappe 2. Der Römerberg mit Markt, Bendergasse, Saalgasse und den Gassen der Ostzeile ist begehbar, die Ostzeile (Römerberg 16 bis 28 und Markt 39) steht in endgültiger Qualität.

## Starten

```sh
cd web
npm install
npm run dev
```

Gehen mit W A S D, umsehen mit der Maus, schneller mit Umschalt. Auf dem Handy links ziehen zum Gehen, rechts zum Umsehen.

## Was ist belegt, was geschätzt?

| | Grundlage |
|---|---|
| Lage und Grundriss von 81 Häusern, Hausnummern und Namen | belegt: städtischer Plan 1:250, von Hand abgelesen, etwa ±0,5 m |
| Brunnen, Nikolaikirche (Lage, Umriss) | belegt: derselbe Plan |
| Geschosszahl, Dachform, Giebel oder Traufe | geschätzt nach dem Vogelschauplan von Delkeskamp 1864 |
| Fenster, Farben, Ladenfronten, Laternen, Pflaster | geschätzt, nach Regeln erzeugt |
| Dom, Paulskirche, Turm der Nikolaikirche | vereinfacht, Höhen geschätzt |
| Häuser außerhalb des Römerbergs | Blockumriss grob nach Plan, Aufteilung erfunden |

### Die Ostzeile im Einzelnen

| Haus | Grundlage |
|---|---|
| 28 Großer Engel, Platzseite | belegt: Maße, Fenster, Erker, Türmchen und Schnitzwerk nach Reiffensteins Ansicht. Firsthöhe, Farben und die Seite zum Markt geschätzt |
| 24 Wilder Mann, 22/20 Kleiner Dachsberg und Schlüssel | belegt: Geschosse, Fenster, Läden, Markisen und Schild nach zwei Fotos von 1870, auf etwa 10 cm abgegriffen. Farben geschätzt. Ob Schild und Läden 1864 schon so aussahen, ist offen |
| 26 Goldener Greif, 18 Großer Laubenberg, 16 Kleine Garküche, Markt 39 Kleiner Engel | nur Einzelheiten belegt (Umbau, Verschieferung, roter Anstrich, Steinerdgeschoss, Ecksäulchen). Maße und Fassadenaufteilung geschätzt, bisher kein Bild ausgewertet |
| Plattenstreifen, Kellerluken mit Gittern und Bohlen | dass es sie gab, ist belegt, ihre Lage geschätzt |
| Rückseiten | geschätzt |

Noch falsch oder nicht vorhanden: Das Gelände ist eben (in Wirklichkeit fällt es zum Main ab), es fehlen Kellertreppen, Mainkai, Schiffe und Menschen. Der Gerechtigkeitsbrunnen ist noch vereinfacht.

Der Plan 1:250 wurde 1870–1879 aufgenommen (Römerberg 1876). Er liefert nur Maße. Was nach 1864 entstand, etwa der Eiserne Steg von 1868, wird weggelassen.

## Quellen

- Kanal-Bau-Vermessungspläne 1:250, Institut für Stadtgeschichte Frankfurt, S8-7 und S8-DA 157 ([Digitalisate](https://digitalisate.frankfurt.de/), dort als gemeinfrei gekennzeichnet)
- F. W. Delkeskamp, Malerischer Plan von Frankfurt am Main, 1864, Institut für Stadtgeschichte, S8-1, 2592
- C. Th. Reiffenstein, Sammlung Frankfurter Ansichten, Historisches Museum Frankfurt, Blatt R1329 und Begleittexte ([Sammlung](https://reiffenstein-sammlung-frankfurt.de/))
- C. F. Mylius, Der Justitia-Brunnen auf dem Römerberg, 1870, zwei Fotografien, Städel Museum, Frankfurt am Main, St.F.4461 und St.F.4528-2 (gemeinfrei)
- Wikipedia, [Römerberg](https://de.wikipedia.org/wiki/R%C3%B6merberg_(Frankfurt_am_Main)), Baugeschichte der einzelnen Häuser

Alle Texturen und Modelle sind selbst erzeugt. Die Schrift des Ladenschilds ist Abril Fatface (SIL Open Font License, `data/schrift/`).

## Neu bauen

```sh
pip install -r requirements.txt     # Python 3.13, enthält Blender als Modul
sh tools/alles.sh                   # etwa anderthalb Minuten
```

## Etappen

1. Römerberg begehbar
2. Eine Häuserzeile in endgültiger Qualität ← hier
3. Altstadt bis Dom und Main
4. Innenstadt bis zu den Wallanlagen
