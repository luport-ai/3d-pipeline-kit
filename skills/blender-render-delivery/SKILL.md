---
name: blender-render-delivery
description: Rendere und prüfe organisierte Blender-Shots mit versionierten PNG-Sequenzen, MP4-Vorschau, eingefrorenen Eingaben und technischen Nachweisen. Nutze dies für Vorschau, finale Ausgabe und Renderfehler.
---

# Blender-Ausgabe

Nutze das gemeinsame CLI im Geschwisterskill `../3d-pipeline-setup/scripts/pipeline3d.py`. Ein Shot benötigt `shot.json` und eine gespeicherte `.blend` innerhalb des Projekts. Erst Kamera, fehlende Dateien und Framebereich prüfen. Nicht die geöffnete Nutzerszene für einen Test überschreiben.

`render --project ROOT --job JOB001 --scene SC01 --shot SH01 --blend Content/JOB001/scenes/SC01/shots/SH01/workfiles/SH01_v001.blend --mode preview` rendert mit halber Auflösung; `--mode final` mit voller Auflösung. Renderer und Szenenlook bleiben aus der `.blend` erhalten. Der Aufruf erzeugt einen neuen Renderordner, Eingabesnapshot, PNG-Sequenz, MP4 und Logs. Zeitlimit mit `--timeout SEKUNDEN` passend setzen; lange Prozesse asynchron verfolgen. Ein Fehler markiert den Render als fehlgeschlagen, ohne ältere Ergebnisse zu löschen.

Danach `verify --project ROOT --job JOB001 --scene SC01 --shot SH01` ausführen. Die Prüfung nutzt ffprobe für Bildrate, Bildanzahl, Auflösung und Dauer sowie die Prüfsumme. Ein bestandener technischer Test ist keine visuelle Freigabe. Film und aussagekräftige Einzelbilder ansehen; Standbilder allein beweisen keine flüssige Animation. Ton wird von dieser Renderhilfe nicht erzeugt; falls beauftragt separat komponieren und synchron prüfen.

Erst nach erfolgreicher Prüfung die konkrete Ausgabedatei als fertig melden. `.blend`, Video, relevante Übersicht und offene Einschränkungen verlinken. Bei fehlendem ffmpeg bleiben die PNGs erhalten; installiere ffmpeg im autorisierten Rahmen und encode diese Sequenz, statt unnötig neu zu rendern. Bei Umzug des Projekts Hostpfade neu konfigurieren und Abhängigkeiten erneut prüfen.
