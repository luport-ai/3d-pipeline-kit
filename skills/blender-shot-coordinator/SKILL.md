---
name: blender-shot-coordinator
description: Koordiniere Blender-Animationsaufträge aus Briefing und Referenzen mit Shot-Datei, Abhängigkeiten, Vorschauen und dokumentierten Prüfungen. Nutze diesen Skill für neue oder wesentlich überarbeitete Shots, nicht für eine einzelne einfache Blender-Operation.
---

# Blender-Shot koordinieren

## Einstieg

Lies vorhandene Shot-Dateien und relevante Szeneninformationen, bevor du einen neuen Ablauf erzeugst. Erhalte ausdrücklich gewählte Figuren, Stil, Timing und Ausgabedaten. Nutze [die Shot-Vorlage](assets/shot-template.md) nur, wenn noch keine geeignete Struktur existiert. Falls vorhanden, lies für Projektkontext `SETUP.md` an der Projektwurzel.

Nutze `new-shot` aus dem Setup-CLI; `shot.json` führt technische Daten, `shot.md` das Briefing. Vergib für einen neuen Auftrag eine eigene `--job`-ID unter `Content/`; Überarbeitungen bleiben im bestehenden Auftrag. Lege bei einem neuen Shot eine führende Datei unter `Content/<job-id>/scenes/<scene-id>/shots/<shot-id>/shot.md` an. Verwende eine Nutzer-ID, wenn vorhanden; kennzeichne eine selbst vergebene ID als Arbeitsnamen. Halte Annahmen getrennt von Anforderungen. Frage nur nach Informationen, die eine wesentliche Entscheidung verhindern; arbeite unabhängig davon mögliche Schritte weiter ab.

## Koordination

- Notiere konkrete Ergebnisse pro Arbeitspaket, Abhängigkeiten und Zustände `offen`, `in_arbeit`, `blockiert` oder `fertig`.
- Prüfe zuerst, ob die angebotenen Blender-Werkzeuge eine laufende Szene erreichen. Unterscheide verfügbare Werkzeuge, tatsächliche erfolgreiche Aufrufe und alternative Ausführung über Blender-Python.
- Trenne Beschaffung, Rig/Animation, Kamera, Ausstattung und Export, wenn diese Trennung für den Auftrag nützlich ist. Ein kleiner Auftrag braucht keine vollständige Produktionspipeline.
- Sorge bei Änderungen an derselben Live-Szene für einen eindeutigen Bearbeiter. Der Skill fordert keine Subagenten oder parallelen Aufgaben an.
- Nutze vorhandene geprüfte Assets. Für eine umfangreichere Asset-Organisation kann der benachbarte [Organizer](../blender-asset-organizer/SKILL.md) verwendet werden.

## Qualität vor Rechenaufwand

Prüfe bei Figuren Anfangs-/Endpose und relevante Kontakte aus der Kamera und einer geeigneten weiteren Ansicht. Beurteile Bewegung zusätzlich in einer kurzen, günstigen Vorschau. Korrigiere konkret sichtbare Probleme vor einem aufwendigen Gesamtrender; führe keine pauschalen Freigabeschleifen ein.

Messbare Anforderungen prüfen: Dauer, Framebereich, Bildrate, Kamerapfad und vereinbarte Kontaktpunkte. Für natürliche Bewegung außerdem visuell auf Fußrutschen, Gewicht, Übergänge und Gelenkverhalten achten. Ein bestandener Zahlencheck ist keine ästhetische Abnahme.

## Übergabe und Fortsetzung

Aktualisiere die Shot-Datei bei bedeutsamen Änderungen: aktuelle `.blend`, verwendete Asset-IDs, Vorschau, geprüfte Eigenschaften, bekannte Probleme und nächster konkreter Schritt. Ein Arbeitspaket ist erst fertig, wenn sein Ergebnis vorhanden und passend geprüft ist. Ungetestete Installationen oder gewünschte Verbesserungen als offen kennzeichnen.

Bestehende Arbeitsstände erhalten; neue Varianten versionieren. Externe Uploads, Installationen oder Beschaffungen nur innerhalb des aktuellen Nutzerauftrags vornehmen. Der Skill erweitert dessen Umfang nicht.
