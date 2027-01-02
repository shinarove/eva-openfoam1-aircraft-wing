# Generelle Dokumentation / Learnings Nino

## Mesh Generierung

Um `skewFaces` sichtbar zu machen in ParaView von einem generierten Mesh, kann man im Case Verzeichnis folgenden
Command ausführen:

```bash
foamToVTK -faceSet skewFaces -constant
```

Dann wird ein `VTK/` Verzeichnis angelegt mit verschiednen Flächensets (`face-set/`), im Set `skewFaces/`
befindet sich dann eine `.vtp`-Datei. Dies kann man in einer offenen ParaView Sitzung als Datei öffnen und in der
Szene sichtbar machen.

### Erste Iteration

Beim ersten erzeugen des Meshes wurde and der hinteren Flügelkante folgende zwei (rot markierte) Flächen als "skewed"
kategorisiert:

![Skewed Flächen](./images/skewed_faces.png)

Nun was aber jetzt viel stärker auffällt ist dieser ausgefranzelte Rand, welcher nicht ganz dem entspricht was erwartet
wurde. Einen Blick auf die Seitenansicht sieht man schnell das die Zellunterteilung an der hinteren Kante noch viel zu
gross ist.

![Seitenansicht von der hinteren Kante des Flügels (direkt an der Wurzel des Flügels, evtl. nicht sehr aussagekräftig)](./images/skewed_faces_xy.png)

Ein Vorschlag von Gemini war nun die Geometrie in mehreren Solids zu unterteilen: `wingSurface`, `wingTip`, `wingRoot` und
`wingTE` (`TE` = trailing edge). Damit man bei der `snappyHexMesh`-Definiton verschiedene Genuaigkeitslevel definieren
kann.

### Zweite Iteration

Bei einem erneuten durchrechnen kam folgendes Ergebnis heraus:

![Seitenansicht der Flügelhinterkante](./images/trailing_edge_xy.png)

Im Vergleich zu vorhin sieht dies schon viel besser aus, wobei es trotzdem noch spezielle Stellen gibt (gewisse Übergange).
Beim betrachten der Hinterkante in 3D fällt zusätzlich auf dass es über oben und unterhalb der Kante solche Artefakte generiert
wurden.

| 3D Anicht (Flügelfläche ausgeblendet) | 3D Ansicht (Flügelfläche eingeblendet) |
| --- | --- |
| ![3D Ansicht 1](./images/trailing_edge_without_skin.png) | ![3D Ansicht 2](./images/trailing_edge_with_skin.png) |

Zusätzlich gemäss `checkMesh` wurden 32 `lowQualityTetFaces` gefunden. Dort erkennt man auch das diese Flächen an der
Hinterkante des Flügels auftretten.

![3D Teilansicht des Flügels mit `lowQualityTetFaces` rot markiert](./images/low_quality_faces.png)

Was auch noch auffällt sind die "Löcher" in der Flügeloberfläche (diese waren Teils schon vorhin vorhanden, sind jetzt aber nochamls deutlicher sichtbar).

![Draufsicht des Flügel mit den sichtbaren Unfeinheiten der Flügeloberfläche](./images/top_down_view.png)
