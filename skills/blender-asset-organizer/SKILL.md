---
name: blender-asset-organizer
description: Organisiere Blender-Modelle, Figuren, Animationsclips, Materialien und HDRIs mit Herkunft, Originaldateien, Ableitungen und Prüfstatus. Nutze diesen Skill beim Importieren oder Katalogisieren von Projekt-Assets, nicht für reine Szenenpositionierung.
---

# Blender-Assets organisieren

## Bestehenden Bestand erhalten

Lies vorhandenes Manifest und die tatsächlichen Dateien. Ergänze die bestehende Struktur statt sie pauschal umzubenennen. Für einen neuen Bestand dient [das Manifest-Muster](assets/asset-manifest.template.json) als Ausgangspunkt. Pfade im Manifest sind relativ zur Projektwurzel; neu eingeführte Asset-IDs müssen eindeutig sein.

## Herkunft und Ableitungen

Bewahre heruntergeladene Originale unter `Assets/original/<asset-id>/` unverändert auf. Bearbeitete Varianten gehören nach `Assets/prepared/<asset-id>/`. Erfasse Quelle/Asset-ID, Urheber falls bekannt, Abrufdatum, Lizenzbeleg und Abhängigkeiten. Authentifizierungsdaten und temporäre signierte Download-URLs nicht im Manifest speichern; öffentliche Produkt-/Asset-Seiten bevorzugen.

Bei unklaren Angaben `null` und einen erklärenden Hinweis verwenden. Lizenz oder Nutzungsfreigabe nicht aus Dateiname, Preis oder Downloadmöglichkeit ableiten. Der Status `ready` bedeutet technisch für den dokumentierten Zweck geprüft; eine separate Lizenznotiz muss erhalten bleiben.

## Prüfung passend zum Typ

- Modelle: Maße, Achsen, Ursprung, Material-/Texturabhängigkeiten und sichtbare Fehler prüfen.
- Figuren: Skelett, Referenzpose, Skalierung, Deformation und Kompatibilität zum Zielrig festhalten.
- Animationen: Quellfigur/-rig, ursprüngliche Bildrate, Dauer, Root Motion oder In-Place, Import-/Retarget-Einstellungen und Ergebnis dokumentieren.
- Materialien/HDRIs: Auflösung, Map-Typen, Farbraumkonvention und Beispielverwendung festhalten.

Wähle Prüfungen nach tatsächlicher Verwendung. Ein Hintergrundobjekt benötigt andere Details als eine animierte Figur in Nahaufnahme. Importiere unbekannte Assets zunächst in eine getrennte Testdatei; Produktions-Rigs nicht versuchsweise überschreiben.

## Status und Ergebnis

Verwende `candidate`, `downloaded`, `imported`, `validated`, `ready` oder `blocked`. Überspringe Zustände nur, wenn ihr Ergebnis bereits nachgewiesen ist. Der Download allein ist kein erfolgreicher Blender-Import.

Speichere Prüfdatum, getestete Blender-/Add-on-Versionen, Testdatei und konkrete Beobachtungen. Referenziere Assets aus Shot-Dateien über ihre ID. Duplikate anhand Inhalt oder Prüfsumme erkennen; Dateien nicht allein wegen ähnlicher Namen löschen oder zusammenführen.

Gib am Ende hinzugefügte bzw. geänderte Einträge und offene Probleme an. Kaufe, veröffentliche oder lade keine Dateien allein aufgrund dieses Skills hoch; beachte den Umfang des aktuellen Nutzerauftrags.

Für den geprüften Poly-Haven-glTF-Weg: Setup-CLI `polyhaven-asset --project ROOT --asset ID --resolution 1k`, danach `prepare-asset --project ROOT --asset ph_ID`. Das erste Kommando lädt Originale, das zweite erstellt eine neue gepackte Blender-Datei, öffnet sie erneut und ergänzt den Prüfnachweis im Manifest. Andere Formate brauchen eigene Importprüfung.
