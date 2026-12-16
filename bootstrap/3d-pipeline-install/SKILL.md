---
name: 3d-pipeline-install
description: Richte das vollständige kostenlose Luport 3D Pipeline-Framework in einem beliebigen bestehenden Projekt ein. Nutze dies bei Aufträgen wie Luport 3D Pipeline installieren, konfigurieren oder für ein neues Projekt bereitstellen.
---

# Luport 3D Pipeline für ein Projekt installieren

Dieser benutzerweit verfügbare Einstieg enthält das Framework als eigenständiges Archiv. Er ist nicht an das ursprüngliche Luport 3D Pipeline-Projekt gebunden.

Ermittle das vom Nutzer gemeinte Projekt; nutze das aktuelle Projekt, wenn eindeutig. Führe `scripts/bootstrap.py --project ABSOLUTER_PROJEKTPFAD` für den Konfliktcheck und danach mit `--apply` aus. Bei nicht im PATH verfügbarem Blender `--blender ABSOLUTER_BINARYPFAD` ergänzen. Das Skript liegt relativ zu diesem Skill und verwendet `assets/framework.zip`.

Lies anschließend im Zielprojekt `.agents/skills/3d-pipeline-setup/SKILL.md` samt `references/host-setup.md` und führe die Einrichtung zu Ende: Hostprogramme, isoliertes Add-on-Profil, Projekt-MCP, Live-Aufruf, konkrete Funktionstests (`gui-test`, `blenderkit-test`, `smoke-test --render`) und eine gerenderte/prüfbare Vorschau. Der BlenderKit-Free-Test benötigt keinen Login; GUI-Test braucht einen Desktop. Fehlende Voraussetzungen als offen ausweisen. Bleibe nicht beim Kopieren der Skill-Dateien stehen. Beachte die bekannten Versionsgrenzen von Adobe-Control-Rig und Rokoko; keine fehlerhaften Pakete als einsatzbereit melden.

Bestehende Arbeitsdateien und andere Frameworks erhalten. Ein neuer Projektauftrag übernimmt keine Accounts, Assets oder Geheimnisse aus dem ursprünglichen Projekt. Kostenloses Basisprofil verwenden, keine Käufe. Installationskonflikte anhand der konkreten Datei lösen; geschützte lokale Änderungen nicht überschreiben.

Nach Abschluss tatsächliche Tests, offene Konto-/Versionsabhängigkeiten und den Einstieg für den ersten Shot nennen. Auf einem anderen Rechner diese ganze Skill-Struktur einschließlich des Archivs installieren; bloßes Kopieren dieser SKILL.md reicht nicht.
