# Luport 3D Pipeline – Prüfbericht

Stand: 16. September 2026. Linux, Blender **5.2.2 LTS**, Blender-Lab-MCP-Add-on/Server-Paket **1.0.3**. Das im MCP-Handshake angezeigte `serverInfo.version` stammt aus dem Server-Framework und ist nicht die Add-on-Paketversion.

Dieser Bericht dokumentiert die durchgeführten lokalen Integrationstests. Die dabei entstandenen Produktionsdaten und Laufzeitprofile wurden anschließend aus dem Entwicklungsrepository ausgelagert. Unten genannte Artefaktpfade beziehen sich auf diese damaligen Testprojekte und sind keine im Git-Repository enthaltenen Dateien. Der Test-Bridge-Prozess wurde für die Bereinigung gestoppt.

## Nachgewiesene Funktionen

| Teil | Konkreter Nachweis | Grenze |
|---|---|---|
| Installer | Elf automatisierte Tests einschließlich Fehlerstatus bei Wiederholung und isolierter Add-on-Auswahl: erneute Installation, Erhalt eigener Änderungen, Dry Run, Pfadprüfung, doppelte Shots, Sperre, Add-on-Quellen, fremde MCP-Einträge, Auftragsisolation und Paketinhalt | Testzahl ist keine Qualitätsbewertung der Animation |
| Projekt-MCP | Echter stdio-Handshake, Werkzeugliste und `execute_blender_code`, zurückgelesener Konfigurationspfad passt zum isolierten Projektprofil | Neue Codex-Sitzungen müssen Projektkonfiguration einlesen |
| Rigify | Menschliches und Vierbeiner-Basisrig erzeugt, sichtbare Segmente an DEF-Knochen, gespeichert und wieder geöffnet | Kein artspezifischer Gang und keine Produktions-Skinning-Abnahme |
| Fuß-IK | Menschlicher Torso bewegt, Fuß-IK-Steuerpositionen bleiben innerhalb der Testtoleranz unverändert | Steuerposition ist nicht automatisch sichtbarer Sohlenkontakt |
| Wiggle Bones 1.1.2 | Flexible Knochenbewegung über 24 Frames, Bewegung gemessen, Action gebacken und Datei gespeichert | Test an einem flexiblen Knochen; komplexe Ketten/Kollisionen separat prüfen |
| A.N.T. Landscape 0.2.0 | Tatsächliches Landschaftsmesh mit 32 × 32 Abtastung erzeugt | Kein GeoTIFF-/DEM-Importtest |
| Archimesh 1.2.5 | Raum-/Wandgeometrie erzeugt | Standardgeometrie, kein vollständiges Architekturprojekt |
| Sapling 0.3.7 | Baumkurven erzeugt; Bevel und Blätter ergänzt und Kamera an Geometrieausdehnung angepasst | Keine Waldsimulation |
| Node Wrangler | Echter GUI-Operator `node.nw_add_texture`, Nodes und Verbindungen geprüft, Screenshot kontrolliert | Test für Textur-Setup; nicht sämtliche Operatoren |
| BlenderKit 3.21.0.260628 | Anonyme Suche und freier Download über Client 1.9.2; Strawberry crate, 19 Meshes, gespeichert/wieder geöffnet, Wiederholung mit Originalerhalt | Keine Konto-/Premium-Prüfung; keine visuelle Materialabnahme |
| glTF | Animierten Würfel exportiert/wieder importiert; 2 m Ortsänderung erhalten | Objektanimation, kein allgemeiner Skelett-Retargetingtest |
| Poly Haven | `wooden_crate_01` in 1K über offizielle API bezogen; Abhängigkeiten geprüft, 3 Meshes und 3 Texturen importiert, gepackt, wieder geöffnet, Lookdev gerendert | CC0-Lizenz/Quelle im Manifest; kein kostenpflichtiges Komfort-Add-on |
| Mixamo | Testdatei Mixamo-FBX CH31_NONPBR + Unarmed Walk Forward (FBX Binary, With Skin, 24 fps, keine Keyframe Reduction, Root Motion), lokal vorliegend importiert | Lokaler Dateipfad |
| Figurenimport | 65 Knochen, 7 Meshes, 33 Frames, aktive Action und messbare Vorwärtsbewegung; neuer CLI-Adapter ebenfalls erfolgreich getestet | Noch kein fertiger Geh-/Stopp- oder Sitzdialog-Shot |
| Renderpipeline | Mehrere separate Shots mit PNG-Sequenz, H.264-MP4, Eingabesnapshot und Prüfsummen; ffprobe kontrolliert FPS, Frames, Dauer und Auflösung | Tests in kleiner Auflösung und mit wenigen Samples |
| Auftragsstruktur | `Assets/` plus `Content/AUFTRAG_ID/`; getrennte Jobs können gleiche Szenen-/Shot-IDs verwenden | Gemeinsame Bibliotheksableitungen dürfen nicht still überschrieben werden |
| Auftragspaket | ZIP enthält Auftragsdateien und explizit referenzierte Bibliotheksassets; andere Jobs bleiben ausgeschlossen | Nicht registrierte externe Blender-Dateien müssen gepackt/erfasst sein |

## Konkrete Dateien

- Projektverbindung: `3d-pipeline-kit/reports/mcp-live.json`.
- Add-on-Aktivierung: `3d-pipeline-kit/reports/addons.json`; individuelle Logs unter `reports/runs/`.
- Funktionstests: `3d-pipeline-kit/reports/smoke-latest.json` und zugehörige `.blend`-Dateien im referenzierten Ordner.
- Produktionsähnliche Testausgaben: `Content/TESTS/scenes/`; führende Dateien sind die jeweiligen `shot.json`.
- Importnachweis: `3d-pipeline-kit/reports/character-import.json` und `Assets/manifest.json`.
- CC0-Lookdev: `3d-pipeline-kit/reports/wooden-crate-lookdev.png` und `Assets/prepared/ph_wooden_crate_01/lookdev.blend`.
- Strukturmigration auf das aktuelle Content-Layout getestet; ursprüngliche JSON-Snapshots blieben erhalten.
- Portabilitätstest: `3d-pipeline-kit/reports/portability.json` meldet bestanden. Aus dem eigenständigen Bootstrap-Archiv wurde ein zweites Projekt neu eingerichtet: acht Basis-Add-ons, eigener Port, echte MCP-Profilprüfung, sämtliche Basistests und drei gerenderte/verifizierte Shots. Kein Zugriff auf Produktionsdateien eines anderen Projekts war nötig.

## Gefundene Fehler und Korrekturen

1. Blender-Extension-UI-Operator im Hintergrund nicht verfügbar: lokale, validierte Extension-Installation verwendet; ZIP-Prüfung, Manifest-ID, Mindestversion und Prüfsumme geprüft. Pakete mit separaten Wheels benötigen einen anderen Installationsweg.
2. A.N.T. erzeugte ohne `refresh=True` kein Mesh: Aufruf korrigiert und praktisch wiederholt.
3. Sapling-Kurven ohne Bevel waren im Render unsichtbar: sichtbare Geometrie/Blätter ergänzt; Geometrie-Erzeugung allein genügte nicht.
4. Importierte Texturen im Hintergrund zunächst nicht geladen: nicht allein `has_data` auswerten; Dateiexistenz, Packen und Dekodierung geprüft.
5. Erste Testkamera beschnitt die Füße am Ende: Blickfeld angepasst, als zweite Renderfassung erhalten. Anfang/Mitte/Ende wurden anhand gerenderter Einzelbilder geprüft. Eine vollständige ästhetische Bewegungsabnahme ist damit nicht behauptet.
6. Sandbox-Hintergrundprozesse blieben beim Audiosystem hängen: hostseitige getrennte Blender-Prozesse beendeten sich korrekt. Keine Änderung der bestehenden Nutzer-GUI-Szene.
7. MCP-Probe startete unmittelbar nach Blender zu früh: `mcp-start` wartet jetzt begrenzt auf den lauschenden Port, bevor der Probe-Aufruf folgt. Dieser Ablauf bestand im frisch installierten zweiten Projekt.
8. Gleichzeitige schreibende CLI-Aufträge werden durch die Projektsperre abgewiesen; eine Add-on-Installation während eines Renderlaufs wurde entsprechend nicht ausgeführt und später eingeplant.

## Nicht funktionsfähige optionale Pakete

**Adobe-Mixamo-Control-Rig 1.11.11:** Import/Aktivierung scheitert im getesteten Blender an entferntem `bpy.app.version_char`. Das kostenlose Add-on dient der Nachbearbeitung importierter Mixamo-Skelette, nicht der Bibliothekssuche. Direkter FBX-Import wurde unabhängig davon erfolgreich nachgewiesen.

**Rokoko Studio Live 1.4.3:** Registrierung ist möglich, konkretes Retargeting scheitert an entferntem `Action.fcurves`. Zusätzlich fehlen optionale Capture/Login-Bibliotheken. Keine globale Python-Installation oder pauschale Kompatibilitätspatches vorgenommen. Fehlende Zusatzbibliotheken allein zu installieren würde den nachgewiesenen Retargetingfehler nicht lösen.

Beide Originalpakete wurden untersucht, aber nicht in das automatisch aktivierte Basisprofil aufgenommen. Kein kostenpflichtiger Ersatz installiert.

## Noch keine Abnahme

Die acht kostenlosen Basis-Erweiterungen sind keine Garantie für perfekte Charakteranimation. Noch nicht abgenommen sind: eine vollständige Shot-Neufassung mit natürlichem Gehen/Stoppen, Sitz- und Blickkontakt; beliebige Rig-Retargetings; artspezifische Vierbeiner- und Fantasiebewegungen; Filmqualität bei Gesichtern/Haut/Fell; Cross-Platform-Installation unter Windows/macOS. Das Framework organisiert und unterstützt diese Arbeit, es ersetzt ihre konkreten Prüfungen nicht.

Eine bereits geöffnete Shot-Datei wurde nicht überschrieben. Die Testclips sind ausdrücklich als Tests gekennzeichnet.

## Ergänzende Installationsabnahme vom 16. September 2026

Separates Testprojekt `/tmp/3d-pipeline-kit-acceptance`, außerhalb des Entwicklungsrepositorys. Acht Basis-Add-ons aus den geprüften Downloadarchiven frisch installiert. Projekt-MCP startete auf eigenem freien Port, Protokolltest und Profilvergleich bestanden, eigener Bridge-Prozess anschließend gestoppt. Eine zuvor bestehende Verbindung zu Port 9876 war nicht erreichbar; das ist keine funktionierende Verbindung zum neuen Testprofil. Der eigenständige Probe-Test behauptet ausdrücklich keine Aktualisierung der Codex-Werkzeugliste.

Node Wrangler: `gui-test` öffnet ausschließlich einen eigenen Blender-Prozess. `node.nw_add_texture` erzeugte Texture Coordinate → Mapping → Image Texture → Principled BSDF → Material Output. JSON-Auswertung und sichtbarer Screenshot stimmen überein. Unabhängige Add-on-Update-Popups werden in diesem Testprozess vermieden.

BlenderKit: `blenderkit-test` verwendet den originalen installierten Client für Suche und Download. Die Such-API erwartet drei Versionsbestandteile; die Dateigröße steht in `fileUploadSize`. Kostenloses Beispiel: **Strawberry crate**, Asset-ID `82a709df-a59d-4e0a-9064-0db5be9d2639`, 19 Meshes, Lizenz `royalty_free` (nicht CC0). Anonymer Download mit explizit leerem Schlüssel, Größenprüfung, Import, Packen und Wiederöffnen bestanden. Original-SHA256: `40954d426a10ae3efc3052d3d82f863fbff29507171a3ec39374c408076637b5`. Originale werden wiederverwendet und Ableitungen versioniert; Quelle/Lizenz/Hashes stehen im Manifest. Client, Cache und mögliche Konto-Einstellungen bleiben unter `3d-pipeline-kit/runtime/blenderkit/`.

Der vollständige Smoke-Lauf bestand erneut, einschließlich dreier gerenderter MP4s mit jeweils 24 Frames, 24 fps und 320 × 180 Pixeln; ffprobe-Prüfungen für Dauer, Auflösung, Framezahl und Prüfsumme bestanden. Dies ist eine technische Installationsabnahme und keine neue filmische Bewegungsabnahme.

Die automatische Abnahme ist jetzt Bestandteil des Setup- und Bootstrap-Skills. Fehlgeschlagene BlenderKit-Wiederholungen ersetzen einen alten Erfolgsstatus. Frühere optionale Installationsfehler bleiben im Sammelbericht sichtbar, verfälschen aber nicht den Rückgabewert eines späteren erfolgreichen Aufrufs für andere Add-ons. Die bekannten inkompatiblen Adobe-/Rokoko-Versionen werden in Blender 5.2.2 vor Aktivierung abgefangen.

Herstellerabgleich: [BlenderKit beschreibt kostenlose Nutzung ohne Login](https://github.com/BlenderKit/Blendkit). Die [Rokoko-Releaseliste](https://github.com/Rokoko/rokoko-studio-live-blender/releases) führt weiterhin 1.4.3 als neuestes stabiles Release; nicht gepinnte Beta-Zweige werden nicht ungeprüft als Ersatz installiert.

**Release-Paket geprüft:** Aus dem neu gebauten, eigenständigen Bootstrap-Archiv wurde anschließend `/tmp/3d-pipeline-kit-release-acceptance` eingerichtet. Alle folgenden Befehle wurden aus den dort installierten Skills ausgeführt und endeten mit Rückgabewert 0: `addons`, `gui-test`, `blenderkit-test`, `configure-mcp`, `mcp-start`, `mcp-probe`, `mcp-stop`. Kein Verweis auf die Quell-Skripte war für diese Abläufe nötig. Die Basispakete wurden aus dem SHA-256-geprüften Downloadcache bezogen; BlenderKit-Suche und Modelldownload liefen tatsächlich online.
