---
name: blender-animation-quality
description: Erstelle und korrigiere Blender-Figurenanimation mit geprüften Rigs, Retargeting, Kontaktphasen und sekundärer Bewegung. Nutze dies für Menschen, Tiere und Kreaturen sowie zur Diagnose unnatürlicher Bewegung.
---

# Bewegung und Figurenqualität

Lies die Shot-Vorgaben unter `Content/<auftrag>/` und das Manifest `Assets/manifest.json`. Prüfe das vorhandene Rig vor der Animation: Maße, Referenzpose, Steuerknochen, IK/FK, Deformation. Nutze Blender-API-Dokumentation der installierten Version; keine historischen Rigify-/Action-Aufrufe ungeprüft übernehmen.

Bei humanoiden Figuren vorhandene passende Bewegungsclips bevorzugen. Mixamo-Control-Rig nur für passende Skelette; Rigify ist eine alternative Steuerstruktur. Eine Umbenennung von Knochen ist kein Retargeting. Rokoko auf der installierten Blender-Version mit einem Quell-/Zielpaar nachweisen. Ungetestete Adapter als experimentell markieren.

Für Tiere und Fantasiewesen zuerst Anatomie, Kontaktfolge und Bewegungstyp festlegen. Menschliche Clips passen nicht automatisch zu Vierbeinern oder Flügeln. Primäre Bewegung gezielt animieren; Wiggle nur für sekundäres Nachschwingen einsetzen. Simulation vor Auslieferung backen und nach erneutem Laden prüfen.

Kontakte zuerst: Standfuß während der Stützphase halten, Sitzkontakt über Beckenposition sichern, Hände bei Berührung auf dem Ziel halten. Root Motion nur einmal anwenden; bei In-Place-Clips Weggeschwindigkeit und Schrittlänge abstimmen. Bewegungsbeginn, Bremsen und Endpose brauchen eigene Übergänge. Blickrichtung an tatsächlichen Augen-/Kopfhöhen ausrichten.

Prüfe Start, Kontaktwechsel, Extremposen und Ende aus Kamera und Seitenansicht, anschließend die vollständige Bewegung. Kleine Bewegung ist nicht automatisch natürlich; kein pauschales Sinuswackeln für alle Körperteile. Messwerte ergänzen die visuelle Prüfung. In `reviews/` festhalten: geprüfte Frames, Fußrutschen, Durchdringungen, Gewicht, Timing, Blickkontakt, bekannte Fehler. Keine ästhetische Abnahme allein aus erfolgreicher Skriptausführung ableiten.
