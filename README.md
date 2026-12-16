# Luport 3D Pipeline

Portables Framework für kostenlose Blender-Produktion mit Codex, Blender-Lab-MCP, isolierten Add-on-Profilen, Asset-Bibliothek und versionierten Shots. Stand: 16. September 2026. Version 0.1.0.

## Quellrepository und Produktionsprojekte

Dieses Repository enthält nur das Framework für **Weiterentwicklung und Installation**. Assets, Clips, Renderausgaben und Blender-Laufzeitprofile entstehen in getrennten Zielprojekten. [Entwickleranleitung](docs/DEVELOPMENT.md).

Nach einem frischen Clone:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/package_framework.py
python3 scripts/install_bootstrap.py --apply
```

Generierte Pakete und installierte lokale Kopien werden nicht in Git versioniert. Der direkte Projektinstaller kann auch ohne Paketbau verwendet werden.

## In einem neuen Codex-Projekt verwenden

Den benutzerweiten Einstieg installiert `python3 scripts/install_bootstrap.py --apply` aus dem gebauten oder entpackten Paket. Danach reicht in einem neuen Codex-Projekt als Auftrag:

> Installiere und konfiguriere Luport 3D Pipeline vollständig für dieses Projekt. Nutze die kostenlose Basis, prüfe MCP und Add-ons mit echten Funktionstests und rendere eine Vorschau. Erhalte vorhandene Projektdateien.

Der Einstieg heißt **3d-pipeline-install**. Er enthält ein eigenes Framework-Archiv und ist nach Installation unabhängig vom ursprünglichen Projektordner. Neue Codex-Tasks müssen den neuen Skill gegebenenfalls erst einlesen. Anschließend liegen die Produktions-Skills projektlokal unter `.agents/skills/`.

Auf einem anderen Rechner das portable Paket entpacken und `bootstrap/3d-pipeline-install` einschließlich `assets/` und `scripts/` im Benutzer-Skill-Verzeichnis installieren. Alternativ das entpackte Framework direkt verwenden:

```bash
python3 install.py install --project /absoluter/pfad/zum/projekt
python3 install.py install --project /absoluter/pfad/zum/projekt --apply
```

Die Vorschau zeigt Konflikte. Sie ist keine zusätzliche Genehmigungsschleife. Danach führt der Setup-Skill die Hostprüfung, Add-on-Installation, MCP-Konfiguration und Tests aus. Ein Kopiervorgang allein bedeutet noch keine einsatzbereite Blender-Verbindung. Details: [Host-Anleitung](skills/3d-pipeline-setup/references/host-setup.md).

## Was eingerichtet wird

| Bestandteil | Aufgabe |
|---|---|
| `3d-pipeline-setup` | Installation, Diagnose, kostenlose Basis, MCP und Funktionstests |
| `blender-shot-coordinator` | Szenen/Shot-Verträge, Abhängigkeiten, Fortschritt |
| `blender-asset-scout` | Kostenlose Quellen, Lizenzen, gezielte Beschaffung |
| `blender-asset-organizer` | Originale, importierte Ableitungen, Herkunft und Prüfnachweise |
| `blender-character-import` | Geprüfter Import vom Nutzer selbst heruntergeladener Figuren (FBX/GLB) mit Lizenzangabe, Skalierungs- und Rig-Check |
| `blender-rig-tools` | Rigify und gebackene sekundäre Bewegung |
| `blender-animation-quality` | Kontakte, Timing, Root Motion und visuelle Bewegungsprüfung |
| `blender-lookdev` | Materialien, Texturen, Licht und Render-Testbilder |
| `blender-render-delivery` | Versionierte Frames, MP4 und unabhängige technische Prüfung |

Kostenloses Basisprofil: **Rigify, Node Wrangler, Wiggle Bones, Blender-Lab-MCP, A.N.T. Landscape, Archimesh, Sapling, BlenderKit**. BlenderKit wird nur mit kostenlosen Assets verwendet. Bezahlte Angebote bleiben in der [ausführlichen Dokumentation](SETUP.md) als Vergleich aufgeführt und werden nicht installiert.

Adobe-Control-Rig 1.11.11 und Rokoko 1.4.3 haben im lokalen Blender 5.2.2 konkrete API-Kompatibilitätsfehler. Die Originalpakete bleiben als diagnostizierte optionale Kandidaten dokumentiert. Der **direkte FBX-Import selbst heruntergeladener Figuren funktioniert ohne diese beiden Add-ons**. Ein allgemeiner produktionsreifer Retargeting-Adapter für beliebige Skelette ist noch nicht nachgewiesen.

## Produktionsstruktur

Wiederverwendbare Downloads und geprüfte Ableitungen liegen in `Assets/`. Jeder Auftrag hat einen eigenen Ordner `Content/AUFTRAG_ID/` mit Briefing, Szenen, Shot-Dateien, Blender-Arbeitsständen, Vorschauen und Ausgaben. `3d-pipeline-kit/` enthält nur Einrichtung, Systemberichte und das isolierte Laufzeitprofil. Das Framework überschreibt keine fremden AGENTS-Anweisungen und ersetzt keine bestehende Codex-Konfiguration. Verwaltete Skill-Dateien und Add-on-Quellen werden auf lokale Änderungen geprüft. [Vollständiger Datenvertrag](skills/3d-pipeline-setup/references/project-contract.md).

```bash
python3 install.py new-shot --project /pfad/projekt --job JOB001 --scene SC01 --shot SH01 --seconds 8 --fps 24
python3 install.py render --project /pfad/projekt --job JOB001 --scene SC01 --shot SH01 --blend Content/JOB001/scenes/SC01/shots/SH01/workfiles/SH01_v001.blend --mode preview
python3 install.py verify --project /pfad/projekt --job JOB001 --scene SC01 --shot SH01
```

Im Zielprojekt ohne `install.py` steht dasselbe CLI unter `.agents/skills/3d-pipeline-setup/scripts/pipeline3d.py`. Mit `--job` wird der Auftrag gewählt; jeder neue Auftrag erhält einen eigenen Ordner. `package-job --project /pfad/projekt --job JOB001` bündelt bei Bedarf seine registrierten Abhängigkeiten unter `Content/JOB001/delivery/`. Die Vorlage erzeugt 192 Frames für acht Sekunden bei 24 fps. `preview` rendert halbe, `final` volle Shot-Auflösung. Quell-`.blend` bleibt beim Rendern erhalten; jede Ausgabe erhält einen neuen Ordner mit Eingabesnapshot, Frames, MP4 und Prüfbericht. Kamera, Animation und Look müssen vorher tatsächlich in der `.blend` aufgebaut werden.

## Eigene Figuren und freie Bibliotheken

Figuren und Bewegungen (zum Beispiel von Mixamo) lädt der Nutzer selbst herunter und beachtet dabei die Nutzungsbedingungen des Anbieters. Das Framework automatisiert keine Downloads, keine Anmeldung und keinen Browser. Der Import-Skill übernimmt nur Dateien aus einem vom Nutzer genannten Ordner und erfasst Herkunft und Lizenz im Asset-Manifest. Bereits importierte Assets funktionieren danach offline.

Figuren-Dateien mit Weitergabebeschränkung werden nicht im Framework-Paket verteilt. [Import-Skill](skills/blender-character-import/SKILL.md). Für offene Modelle, Texturen, HDRIs, Häuser, Tiere und Höhenkarten enthält der [Quellenkatalog](skills/blender-asset-scout/references/sources.md) unter anderem Poly Haven, ambientCG, Kenney, Quaternius, Poly Pizza, Smithsonian, NASA, USGS, OpenTopography und OSM. Jede konkrete Asset-Lizenz bleibt im Manifest erhalten.

Ein praktisch geprüfter freier Modellweg:

```bash
python3 install.py polyhaven-asset --project /pfad/projekt --asset wooden_crate_01 --resolution 1k
python3 install.py prepare-asset --project /pfad/projekt --asset ph_wooden_crate_01
```

Hinweis: Die Poly-Haven-API hat eigene Nutzungsbedingungen, siehe <https://polyhaven.com/our-api>.

## Teststatus und Grenzen

**Portabilität praktisch nachgewiesen:** Ein zweites leeres Projekt wurde aus dem eigenständigen Bootstrap-Archiv mit acht Add-ons, eigener MCP-Verbindung und drei erfolgreichen Testvideos eingerichtet.

Der [Testbericht](docs/TEST_REPORT.md) unterscheidet Aktivierung, konkrete Funktionsprüfung, technischen Export und visuelle Qualität. Wiederholbarer Basistest in einem eingerichteten separaten Zielprojekt: `python3 install.py smoke-test --project /pfad/zum/zielprojekt --render`. Die damaligen Testdateien und Assets werden nicht mit diesem Repository verteilt.

Das Framework ist ein Werkzeugkasten für organisierte Produktion. Ein bestandener Import oder kurzer Testrender beweist keine fertige Spielfilmqualität, keinen natürlichen Geh-/Stopp-Übergang und keine vollautomatische Bearbeitung beliebiger Figuren. Solche Ergebnisse werden shotweise geprüft. Bisheriger Plattformtest: Linux, Blender 5.2.2 LTS, Blender-Lab-MCP 1.0.3. Windows/macOS benötigen separate Hosttests.

Kosten der eingerichteten Software/Asset-Basis: **keine Lizenz- oder Abogebühren**. Vorhandene Hardware, Strom, Speicher und die verwendete Codex-/Modellnutzung sind davon getrennt. Ein Renderfarm- oder kostenpflichtiger KI-Dienst wird nicht eingerichtet.

Zusätzliche Installationsabnahme im Zielprojekt: `gui-test --project ROOT` für Node Wrangler und `blenderkit-test --project ROOT` für einen kostenlosen anonymen Modelldownload samt Import/Wiederöffnen. Beide Befehle werden wie `smoke-test` über `install.py` beziehungsweise das installierte Setup-CLI aufgerufen. BlenderKit-Client und Konto-Einstellungen bleiben im Laufzeitprofil; Assets werden separat katalogisiert.

## Lizenz

Dieses Projekt steht unter der [MIT-Lizenz](LICENSE). Assets, Figuren und Add-ons Dritter behalten ihre eigenen Lizenzen und werden nicht mitgeliefert.
