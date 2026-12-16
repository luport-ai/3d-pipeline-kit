# Host, MCP und neue Projekte

## Vorhandenen Host verwenden

Python 3.11+, Blender und `ffmpeg`/`ffprobe` suchen. Getestet wurde unter Linux mit Blender 5.2.2 LTS mit Blender-Lab-MCP 1.0.3 geprüft. Für die gepinnte MCP-Erweiterung wird mindestens Blender 5.1 benötigt. Nicht ungeprüft dieselbe Add-on-Auswahl in ältere Blender-Versionen installieren.

Das Setup-CLI findet sich nach der Installation unter `.agents/skills/3d-pipeline-setup/scripts/pipeline3d.py`. Alle folgenden Befehle beziehen sich auf dieses Skript; ROOT ist das ausdrücklich gewählte, bereits existierende Projektverzeichnis.

```bash
python3 CLI install --project ROOT --blender BLENDER_BINARY --apply
python3 CLI doctor --project ROOT
python3 CLI addons --project ROOT
python3 CLI configure-mcp --project ROOT --server MCP_SERVER_BINARY
python3 CLI mcp-start --project ROOT
python3 CLI mcp-probe --project ROOT
python3 CLI gui-test --project ROOT
python3 CLI blenderkit-test --project ROOT
python3 CLI smoke-test --project ROOT --render
```

`CLI`, `ROOT`, `BLENDER_BINARY` und `MCP_SERVER_BINARY` sind Platzhalter, vor Ausführung durch ermittelte Pfade ersetzen. `configure-mcp` kann einen bereits global unter `blender` konfigurierten Server entdecken. Ohne expliziten Port wird ein verfügbarer lokaler Port ausgewählt und gespeichert. Verfügbarkeitsprüfung und Prozessstart sind zeitlich getrennt; belegt zwischenzeitlich ein anderer Prozess den Port, anderen Port konfigurieren, nicht dessen Prozess beenden.

`mcp-start` startet einen eigenen Blender-Hintergrundprozess. `mcp-probe` führt einen echten MCP-Handshake und `execute_blender_code` aus und überprüft das Projektprofil. `mcp-stop` beendet ausschließlich den verzeichneten Prozess nach Identitätsprüfung; dieser Stop-Helfer ist derzeit Linux-spezifisch. Für sichtbare Bearbeitung `launch` verwenden. GUI und Hintergrundinstanz sind getrennte Szenen: gewünschte Instanz bewusst an denselben Projektport anbinden, vorher die andere Projekt-Bridge stoppen.

Die Projektkonfiguration `.codex/config.toml` wird ergänzt, andere MCP-Server werden erhalten. Codex muss dem Projekt vertrauen und die neue Konfiguration einlesen; ein neuer Task oder Neuladen kann dafür erforderlich sein. Bis Werkzeuge in der Sitzung verfügbar sind, können das CLI und sein eigenständiger MCP-Probe-Client arbeiten. Nicht behaupten, dass ein CLI-Test bereits die Werkzeugliste der laufenden Codex-Sitzung verändert hat.

## Fehlende Programme installieren

Bestehende passende Installationen wiederverwenden. Betriebssystem/Architektur feststellen und offizielle Binärpakete nutzen: [Blender-Downloads](https://www.blender.org/download/), [Blender-Releases](https://download.blender.org/release/), [FFmpeg](https://ffmpeg.org/download.html). Blender-Archiv gegen veröffentlichte Prüfsummen prüfen; benutzereigene Installation bevorzugen, vorhandene Version nicht ungefragt ersetzen. Unter Linux kann Blender aus dem entpackten Archiv gestartet werden; unter macOS/Windows unterscheiden sich Pfade und Installationsschritte. Der aktuelle Integrationstest deckt Linux ab, nicht diese Betriebssysteme.

Der MCP-Server ist **Blender Lab**, nicht ein gleichnamiges Community-Paket. Upstream-Projekt: [projects.blender.org/lab/blender_mcp](https://projects.blender.org/lab/blender_mcp). Eine eigene Python-Umgebung erstellen, den zum Add-on passenden Release beziehen und dessen `mcp`-Unterprojekt installieren. Der offizielle Git-Installationsweg lautet:

```bash
python3 -m venv MCP_ENV
MCP_ENV/bin/python -m pip install 'git+https://projects.blender.org/lab/blender_mcp.git@v1.0.3#subdirectory=mcp'
```

Unter Windows `Scripts/python.exe` verwenden. Existenz des Tags und aktuelle Herstelleranleitung vor einer Neuinstallation prüfen. Dies ist eine Installationsanleitung; im Test wurde ein bereits vorhandener Server 1.0.3 verwendet, keine Neuinstallation über diesen Git-Befehl getestet. Anschließend Server-Binary, Paketversion und `mcp-probe` nachweisen. Nicht blind `pip install blender-mcp` nutzen: Namensgleichheit beweist nicht die richtige Herkunft.

## Profil und Kompatibilität

Die drei Blender-Umgebungsvariablen `BLENDER_USER_CONFIG`, `BLENDER_USER_SCRIPTS`, `BLENDER_USER_EXTENSIONS` zeigen auf `ROOT/3d-pipeline-kit/runtime/`. Globale Add-ons bleiben unberührt. Downloads sind mit SHA-256 gepinnt. Veränderte Add-on-Quelldateien werden nicht überschrieben; Versionswechsel benötigen eine bewusste Migration und erneute Tests.

Kostenloses Basisprofil: Rigify, Node Wrangler, Wiggle Bones, Blender-Lab-MCP, A.N.T. Landscape, Archimesh, Sapling, BlenderKit. Bei BlenderKit nur freie Inhalte. Der geprüfte Free-Download funktioniert anonym. `blenderkit-test` sucht ein freies Modell unter 25 MB über den mitgelieferten Client und prüft Import/Wiederöffnen; kein allgemeiner Asset-Suchbefehl. Die aktuelle Suchauswahl kann sich beim Anbieter ändern. Client, Cache und mögliche Zugangsdaten liegen unter `3d-pipeline-kit/runtime/blenderkit/`; getestete Originale und vorbereitete Dateien werden getrennt unter `Assets/` katalogisiert. Bei manuellen GUI-Downloads Assets anschließend mit dem Asset-Organizer erfassen; den gesamten Client-Cache nicht ausliefern. Die optionalen Pakete `mixamo` und `rokoko` sind im Katalog dokumentiert, aber nicht im Basisprofil: Adobe 1.11.11 verwendet das entfernte `bpy.app.version_char`; Rokoko 1.4.3 greift beim Retargeting auf das entfernte `Action.fcurves` zu. Ein erfolgreicher Mixamo-FBX-Import braucht dieses Control-Rig nicht.

In einer Testumgebung mit Shell-Sandbox hing Blender beim Beenden am Audiosystem; derselbe getrennte Hintergrundlauf ohne Sandbox beendete sich korrekt. Nur den eigenen Testprozess nach Timeout beenden, niemals pauschal alle Blender-Prozesse. Tests mit erforderlichen Hostrechten ausführen und Ergebnis protokollieren.

## Wiederholbare Abnahme

`gui-test` erstellt einen Shader-Editor, führt `node.nw_add_texture` aus und prüft Nodes/Verbindungen. Nachweise: `reports/gui-latest.json`, im dort referenzierten Ordner `.blend`, Screenshot und Log. Der Test deaktiviert BlenderKit nur im eigenen GUI-Prozess, damit Update-Popups den Test nicht stören; gespeicherte Add-on-Einstellungen bleiben erhalten.

`blenderkit-test` hinterlegt `reports/blenderkit-latest.json` und Quellen-/Lizenz-/Hashangaben in `Assets/manifest.json`. Wiederholungen erhalten vorhandene Originaldateien und erzeugen neue vorbereitete Fassungen. Ein fehlgeschlagener Wiederholungstest überschreibt den bisherigen Erfolgsstatus. Internetzugang und ein verfügbarer unterstützter Client-Port sind erforderlich.

Die bekannten inkompatiblen optionalen Versionen werden unter Blender 5.2.2 vor Aktivierung abgewiesen. Ein früherer optionaler Fehler bleibt im Sammelbericht sichtbar, lässt aber einen späteren erfolgreichen Aufruf nur für Basis-Add-ons nicht mehr fehlschlagen. Andere Blender-Versionen benötigen eigene Tests.
