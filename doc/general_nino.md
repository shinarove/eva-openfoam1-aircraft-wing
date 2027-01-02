# Generelle Dokumentation / Learnings Nino

## Mesh Generierung

Um `skewFaces` sichtbar zu machen in ParaView von einem generierten Mesh, kann man im Case Verzeichnis folgenden
Command ausführen:

```bash
foamToVTK -faceSet skewFaces -constant
```

Dann wird ein `VTK/` Verzeichnis angelegt mit verschiednen Flächensets (`face-set/`) und dann im Set `skewFaces/`
befindet sich dann eine `.vtp`-Datei. Dies kann man in einer offnen ParaView Sitzung als Datei öffnen und in der
Szene sichtbar machen.

Beim ersten erzeugen des Meshes wurde and der hinteren Flügelkante folgende zwei (rot markierte) Flächen als "skewed"
kategorisiert:

![Skewed Flächen](./images/skewed_faces.png)

Nun was aber jetzt viel stärker auffällt ist dieser ausgefranzelte Rand, welcher nicht ganz dem entspricht was erwartet
wurde. Einen Blick auf die Seitenansicht sieht man schnell das die Zellunterteilung an der hinteren Kante noch viel zu
gross ist.

![Seitenansicht von der hinteren Kante des Flügels](./images/skewed_faces_xy.png)
