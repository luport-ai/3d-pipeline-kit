---
name: 3d-pipeline-setup
description: Installiere und diagnostiziere ein portables Luport 3D Pipeline-Projekt mit kostenlosen Add-ons, MCP-Anbindung, Shot-Struktur und reproduzierbarer Renderausgabe. Nutze dies für Einrichtung, Umzug, Reparatur und Bereitschaftsprüfung.
---

# Luport 3D Pipeline einrichten

Arbeite im ausdrücklich gewählten Zielprojekt. Ein Setup-Auftrag autorisiert die dafür nötigen kostenlosen Installationen; er autorisiert keine Käufe. Bestehende AGENTS.md, Codex-Konfiguration, Szenen und Assets erhalten. Keine neue Freigabeschleife für bereits beauftragte Schritte.

## Installation

Nutze `scripts/pipeline3d.py` relativ zu diesem Skill, nicht relativ zum Arbeitsverzeichnis. Python 3.11+ wird benötigt. Der Befehl `install --project ABSOLUTER_PFAD` zeigt Änderungen; `--apply` führt sie aus. Die Vorschau ist ein technischer Konfliktcheck, keine zusätzliche Nutzerfreigabe. Der Installer kopiert die benachbarten Blender-Skills nach `.agents/skills/` und führt Änderungen per Prüfsumme nach. Lokal geänderte verwaltete Dateien führen zum Konflikt statt Überschreiben.

1. Blender-Binary und ffmpeg/ffprobe suchen; `--blender` oder `PIPELINE3D_BLENDER` setzen, wenn nicht im PATH. Für die aktuelle Blender-Lab-MCP-Version mindestens Blender 5.1. Fehlende Programme nach [Host-Anleitung](references/host-setup.md) einrichten.
2. Installer-Vorschau, dann `install --project ... --apply` ausführen.
3. `doctor --project ...` prüft Blender separat im Hintergrund.
4. `addons --project ...` installiert die acht kostenlosen Basiserweiterungen aus `assets/addons.lock.json` in das isolierte Blender-Profil des Projekts. Ergebnisse einzeln prüfen; aktivierbar ist nicht gleich funktional geprüft. Netzwerk- oder Versionsfehler offen melden und andere Schritte fortsetzen.
5. MCP nach der Host-Anleitung verbinden und einen echten lesenden Aufruf ausführen. Eine bereits offene Szene zunächst auf Pfad und ungespeicherte Änderungen prüfen. Keine fremde Szene zurücksetzen. GUI des Projekts mit `launch --project ...` starten, wenn erforderlich; niemals mehrere Bridge-Server auf demselben Port unbemerkt starten.
6. `gui-test --project ...` prüft Node Wranglers echten Textur-Setup-Operator in einer separaten Blender-Oberfläche. Ein Desktop ist erforderlich; auf reinen Servern als nicht geprüft ausweisen. `blenderkit-test --project ...` prüft anonyme Suche, freien Modelldownload, Import, Packen und Wiederöffnen; benötigt Netzwerk, keinen Login. Die Lizenz wird im Asset-Manifest erfasst. Beide Befehle arbeiten in eigenen Prozessen und schreiben Berichte.
7. `smoke-test --project ... --render` führt konkrete Rig-, Geometrie-, Physik- und glTF-Tests in einem separaten Prozess aus. Danach einen getrennten Smoke-Test rendern und mit `verify` prüfen. Erst danach die konkret getesteten Fähigkeiten als bereit dokumentieren.

## Zustände und Fortsetzung

`3d-pipeline-kit/project.json` führt Projektparameter und Shots; `Assets/` die Bibliothek und `Content/<auftrag>/` alle Auftragsdateien; `3d-pipeline-kit/reports/` enthält Nachweise. Eine gute Headless-Prüfung beweist keine Live-MCP-Verbindung. Account-Login ist kein Add-on-Installationstest. Bei Diensten mit nötiger Anmeldung (zum Beispiel Rokoko) die Anmeldung offen benennen; Figuren-Downloads macht der Nutzer selbst; BlenderKit-Free benötigt für den geprüften Ablauf keinen Account; keine Zugangsdaten im Projekt ablegen.

Für mehrere Shots [blender-shot-coordinator](../blender-shot-coordinator/SKILL.md), für Beschaffung [blender-asset-scout](../blender-asset-scout/SKILL.md), für Import [blender-asset-organizer](../blender-asset-organizer/SKILL.md), für Bewegung [blender-animation-quality](../blender-animation-quality/SKILL.md), für Renderausgabe [blender-render-delivery](../blender-render-delivery/SKILL.md) verwenden. Diese Geschwister werden gemeinsam installiert.

Lies [Projektkonventionen](references/project-contract.md) vor der ersten Produktion. Add-on-Katalog und Quellen sind Ausgangspunkte; neue Downloads vor Aktivierung auf Hersteller, Version, Kostenfreiheit und Kompatibilität prüfen. Keine automatische Installation sämtlicher Recherchekandidaten.

Für geprüfte Rig-Erzeugung und Wiggle-Bakes [blender-rig-tools](../blender-rig-tools/SKILL.md), für vom Nutzer heruntergeladene FBX/GLB-Figuren [blender-character-import](../blender-character-import/SKILL.md), für Materialien und Licht [blender-lookdev](../blender-lookdev/SKILL.md) lesen.
