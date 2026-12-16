---
name: blender-rig-tools
description: Erzeuge und prüfe Rigify-Rigs für Menschen und Vierbeiner sowie gebackene Wiggle-Bewegung. Nutze dies für konkrete Rig-Erzeugung und sekundäre Knochenbewegung, nicht als automatischen Gang- oder Schauspielgenerator.
---

# Erprobte Rig-Operationen

Lies zuerst das vorhandene Rig und die Shot-Anforderungen. Die Referenzimplementierung `../3d-pipeline-setup/scripts/smoke_scene.py` enthält unter `rig()` und `wiggle()` auf Blender 5.2.2 getestete Abläufe. Der ganze Smoke-Test löscht seine eigene Testszene und darf ausschließlich über `smoke-test` in einem getrennten Prozess laufen. Keinen solchen Reset in einer Nutzer-Live-Szene ausführen.

Rigify: aktives Meta-Rig nach `object.armature_basic_human_metarig_add` oder `object.armature_basic_quadruped_metarig_add` mit `pose.rigify_generate` erzeugen. Ergebnis-Rig und DEF-Knochen nachlesen, keine angenommene Knochenliste blind verwenden. Steuerknochen animieren, Mesh über passende DEF-Gewichte deformieren. Bei neuen Proportionen Gewichte prüfen; Rig-Erzeugung allein prüft keine Hautdeformation. Eigene Benutzeranpassungen auf dem Steuer-Rig dokumentieren, vor einer Neugenerierung sichern.

Im menschlichen Test wurde `torso` vertikal bewegt, während `foot_ik.L/R` ortsfest blieben. Dieser Nachweis betrifft Steuerpositionen. Für einen echten Gehclip müssen die sichtbaren Sohlen in ihren Stützphasen zusätzlich gemessen und die gesamten Übergänge angesehen werden. Für Sitzhaltung Becken-/Sitzfläche und Fußauflage anhand tatsächlicher Abmessungen bestimmen.

Wiggle Bones 1.1.2: Scene aktivieren, `pose_bone.wiggle.tail` oder den passenden Kopfmodus setzen, `wiggle.rebuild`, `wiggle.reset`, sequenziell Frames auswerten. `wiggle.bake` verlangt geeigneten Pose-Kontext und ausgewählte flexible Knochen. Die gebackene Action erhalten, dann Simulation einfrieren und die Wiedergabe nach Wiederöffnen vergleichen. Primären Gang, Kontakte und Blickrichtung zuerst gezielt animieren. Keine pauschale Simulation aller Knochen.

Getestete Grenzen: menschliches Basisrig, einfaches Vierbeinerrig, einzelne flexible Knochenschwingung. Flügel, Gesicht, Fell, komplexe Kollisionen und artspezifische Gänge brauchen eigene Tests.
