# Kostenlose Quellen und Blender-Erweiterungen

Recherche: 16. September 2026. Die Tabelle beschreibt geeignete Quellen, nicht einen lokal heruntergeladenen Gesamtbestand. Lizenz und Downloadbedingungen des konkreten Assets erfassen. „Kostenlos“ bezeichnet den genannten Downloadweg; optionale Komfort-Add-ons oder Abos können separat kostenpflichtig sein.

## Modelle, Gebäude, Props und Figuren

| Quelle | Inhalt und sinnvoller Einsatz | Kosten, Lizenz, Zugang und Import |
|---|---|---|
| [Poly Haven](https://polyhaven.com/) | Fotorealistische Props, Möbel, Felsen, Natur- und Gebäudeteile; außerdem Materialien/HDRIs | Assets CC0, Direktdownload kostenlos. `.blend`/glTF je Angebot; Abhängigkeiten mitführen. [API](https://polyhaven.com/our-api) separat nach aktuellen Dienstbedingungen nutzen |
| [Blendkit / BlenderKit](https://www.blendkit.com/plans/pricing/) | Breite integrierte Suche nach Modellen, Möbeln, Architektur, Materialien, Szenen und HDRIs | Free-Bestand kostenlos; Full/Business getrennt. Add-on und Website. Je Asset [CC0 oder Royalty-Free](https://www.blendkit.com/docs/licenses/); kostenlose Inhalte sind nicht sämtlich CC0 |
| [Kenney](https://kenney.nl/assets/) | Stilisierte Props, Fahrzeuge, Gebäude und ganze zusammenpassende Sets | Asset-Pakete laut [FAQ](https://kenney.nl/support) CC0; passende 3D-Pakete auswählen. Kommerzielle Werkzeuge von freien Assets unterscheiden. ZIP mit verschiedenen Formaten |
| [Quaternius](https://quaternius.com/) | Stilisierte Figuren, animierte Tiere, Vegetation, Gebäude, Fahrzeuge, Animationen | Kostenlose Pakete anhand der jeweiligen Packseite auswählen, z. B. [Buildings CC0](https://quaternius.com/packs/buildings.html). Umfang/Formate/Animationen pro Paket prüfen; nicht alle Figuren haben dasselbe Skelett |
| [Poly Pizza](https://poly.pizza/) | Viele einfache Low-Poly-Objekte für Blocking und stilisierte Szenen | Lizenz je Modell, häufig CC0 oder CC BY; Attribution speichern. [Beispiel für Modell-Credits](https://poly.pizza/l/a8UTwHoG4K/credits) |
| [ShareTextures](https://www.sharetextures.com/models) | Modelle und PBR-Texturen, besonders Ausstattung und Architektur | Website-Downloads laut [Anbieter](https://www.sharetextures.com/about) CC0. Kostenpflichtiges Komfort-Plugin nicht voraussetzen; konkrete Auflösung/Zugang prüfen |
| [Sketchfab](https://sketchfab.com/) | Große Auswahl einschließlich Scans, Tiere, Architektur und Kulturobjekte | Nur ausdrücklich herunterladbare kostenlose Modelle; Lizenz und mögliche Attribution pro Asset. API erfordert [Authentifizierung](https://sketchfab.com/terms). Ein sichtbares Modell ist nicht automatisch downloadbar |
| [Smithsonian 3D](https://3d.si.edu/) | Scans von historischen Objekten, Fossilien, Naturkunde und Requisiten | Die [CC0-Kennzeichnung](https://www.si.edu/openaccess/faq) pro Objekt prüfen. Häufig hohe Polygonzahlen und kein Rig; für Animation ggf. Retopologie nötig |
| [NASA 3D Resources](https://www.nasa.gov/3d-resources/) | Raumfahrzeuge, Missionstechnik, wissenschaftliche Modelle | Kostenlose Downloads; objektbezogene Hinweise und NASA-Nutzungsregeln erhalten. Für viele Motive GLB/andere Formate verfügbar; kein allgemeiner Film-Prop-Katalog |
| [Blender Studio](https://studio.blender.org/) | Produktionsfiguren, Beispielprojekte und Rigs | Nur tatsächlich frei zugängliche Downloads verwenden; Lizenz pro Asset erhalten. Mitgliedschaft nicht voraussetzen; Rig-Abhängigkeiten und Version prüfen |
| [Mixamo](https://www.mixamo.com/) | Humanoide Figuren und Bewegungen | Kostenloser Dienst mit Adobe-Anmeldung; Download nur durch den Nutzer selbst, keine Automatisierung; [FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html). FBX-Import, Root Motion und Skelettkompatibilität testen. Keine allgemeine Quelle für Vierbeiner |

## Texturen, HDRIs und Oberflächenhöhen

| Quelle | Inhalt | Importhinweis |
|---|---|---|
| [ambientCG](https://ambientcg.com/) | CC0-PBR-Materialien, HDRIs und Modelle | Download ohne Supporter-Abo; Base Color als Farbe, Normal/Roughness/Height als Daten verwenden. Height/Displacement verfügbar je Asset |
| [Poly Haven](https://polyhaven.com/) | CC0-Materialien und HDRIs | Zunächst 1K/2K für Tests; höhere Auflösung nach Kameraabstand. HDRI als World-Umgebung, Displacement mit definiertem Maßstab |
| [cgbookcase](https://www.cgbookcase.com/) | Kostenlose PBR-Texturen; [Urheber bestätigt CC0](https://www.dorianzgraggen.com/projects/cgbookcase/) | Karten zu einem Material zusammenführen; Height Map ist Oberflächenrelief, kein geografisches Höhenmodell |
| [ShareTextures](https://www.sharetextures.com/about) | CC0-Texturen und Modelle | Downloads nach benötigter Auflösung auswählen; kostenpflichtige Integration ist nicht erforderlich |

## Landschaften und reale Höhen-/Gebäudedaten

| Quelle / Werkzeug | Was es liefert | Zugang und Einbindung |
|---|---|---|
| [OpenTopography](https://opentopography.org/developers) | Globale DEM-Datensätze, unter anderem SRTM und Copernicus | API-Key über Konto; einzelne Datensätze, Quoten und aktuelle Zugangsberechtigung prüfen. GeoTIFF über BlenderGIS oder vorverarbeitetes Raster importieren. Freier API-Key ist keine pauschale Zusage für jeden Datensatz/Umfang |
| [USGS 3DEP / National Map](https://www.usgs.gov/faqs/what-types-elevation-datasets-are-available-what-formats-do-they-come-and-where-can-i-download) | US-Höhendaten unterschiedlicher Auflösung, teilweise LiDAR | USGS-3DEP-Daten sind Public Domain. GeoTIFF/DEM, für Punktwolken vorab Konvertierung. Erst kleinen Ausschnitt und dessen Metadaten verwenden |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) + [Geofabrik](https://download.geofabrik.de/) | Gebäudegrundrisse, Straßen und Kartendaten | Kostenloser Geofabrik-Download, ODbL und Attribution berücksichtigen. OSM ist kein fertig texturiertes Stadtmodell; Gebäudehöhen sind nicht überall vorhanden |
| [BlenderGIS](https://github.com/domlysz/BlenderGIS) | Import von GeoTIFF, DEM, Shapefile und OSM sowie Georeferenzierung | Freies Add-on; [DEM-Import](https://github.com/domlysz/BlenderGIS/wiki/Import-DEM-grid). GDAL kann je Format erforderlich sein. Blender-5.2-Funktion hier noch nicht nachgewiesen |
| [A.N.T. Landscape](https://extensions.blender.org/add-ons/antlandscape/) | Prozedurale Berge, Hügel und Gelände | Kostenlose Blender-Erweiterung. Für erfundene Landschaften ohne externe Höhendaten; kein geographisch exaktes Gelände |

Für Deutschland zusätzlich die Open-Data-Portale des gewünschten Bundeslandes gezielt nach DGM, DOM und LoD2-Gebäuden durchsuchen. Keine pauschale Verfügbarkeit oder einheitliche Lizenz behaupten. DGM bildet Gelände ab, DOM enthält auch Aufbauten; diese Wahl verändert das Ergebnis erheblich.

## Weitere kostenlose Bauwerkzeuge

| Werkzeug | Nutzen | Status im Framework |
|---|---|---|
| [Archimesh](https://extensions.blender.org/add-ons/archimesh/) | Räume, Türen, Fenster, einfache Architektur | Gepinnter Installationskandidat; Funktionsergebnis im Projektbericht |
| [Sapling Tree Gen](https://extensions.blender.org/add-ons/sapling-tree-gen/) | Parametrische Bäume | Gepinnter Installationskandidat; Geometrie/Blätter und Renderbedarf prüfen |
| [Rigify](https://developer.blender.org/docs/features/animation/rigify/) | Modulare Figuren-Rigs | Kostenlose Basis; konkrete Rig-Erzeugung testen |
| [Wiggle Bones](https://github.com/Hans-xwh/wiggle-bones) | Sekundäre Bewegung, etwa Schweife und Fühler | Kostenlos; Bake und erneut geladenes Ergebnis prüfen |
| Node Wrangler | Schnellere Materialbearbeitung in Blender | Gebündeltes Add-on, wenn in der Blender-Installation vorhanden |
| Geometry Nodes, Asset Browser, Cloth, Rigid Body, Fluid, Compositor | Verteilung von Pflanzen/Props, Bibliotheken, Effekte und Bildfertigstellung | Blender-Bordmittel; keine zusätzliche kostenpflichtige Erweiterung erforderlich |

## Auswahlregeln für die automatische Beschaffung

1. Stil und Sichtbarkeit entscheiden: Kenney/Quaternius für stilisierte Sets; Poly Haven/ambientCG für realistische Oberflächen; GIS für reale Orte.
2. Animation separat bewerten: geriggt, passende Deformation, Bewegungsclips, Root Motion, Lizenz. Ein fotorealistischer Scan ist oft nur ein starres Objekt.
3. Bevorzugte Importformate: `.blend` für Blender-native Inhalte, `.glb` für gebündelte PBR-Modelle, FBX/BVH für geeignete Animationen. OBJ für statische Geometrie. GeoTIFF braucht geographische Interpretation.
4. Für Terrain: CRS, Bounds, Pixelauflösung, Höheneinheit, Nullpunkt, NoData, DGM/DOM und Skalierung im Manifest erfassen. Kein 8-Bit-Screenshot als präzise Heightmap verwenden.
5. Genau ein kleines Asset pro neuer Quelle als Download-/Import-/Renderprobe testen. Danach erst größere Mengen. Die Rechercheliste ist keine Aufforderung zum vollständigen Spiegeln einer Bibliothek.

Kostenpflichtige Vergleichsangebote bleiben im Hauptdokument; der Produktionsstandard dieses Pakets ist kostenlos.
