# Frankfurt 1864

Das alte Frankfurt am Main im Maßstab 1:1, zu Fuß begehbar im Browser. Dargestellt ist der **Sommer 1864**.

**Stand:** Etappe 1, der Römerberg mit Markt, Bendergasse, Saalgasse und den Gassen der Ostzeile.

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

Noch falsch oder nicht vorhanden: Das Gelände ist eben (in Wirklichkeit fällt es zum Main ab), die Treppen und Terrassen vor der Ostzeile fehlen, ebenso Mainkai, Schiffe und Menschen.

Der Plan 1:250 wurde 1870–1879 aufgenommen (Römerberg 1876). Er liefert nur Maße. Was nach 1864 entstand, etwa der Eiserne Steg von 1868, wird weggelassen.

## Quellen

- Kanal-Bau-Vermessungspläne 1:250, Institut für Stadtgeschichte Frankfurt, S8-7 und S8-DA 157 ([Digitalisate](https://digitalisate.frankfurt.de/), dort als gemeinfrei gekennzeichnet)
- F. W. Delkeskamp, Malerischer Plan von Frankfurt am Main, 1864, Institut für Stadtgeschichte, S8-1, 2592

Alle Texturen und Modelle sind selbst erzeugt.

## Neu bauen

```sh
pip install -r requirements.txt     # Python 3.13, enthält Blender als Modul
sh tools/alles.sh                   # etwa eine Minute
```

## Etappen

1. Römerberg begehbar ← hier
2. Eine Straße in endgültiger Qualität
3. Altstadt bis Dom und Main
4. Innenstadt bis zu den Wallanlagen
