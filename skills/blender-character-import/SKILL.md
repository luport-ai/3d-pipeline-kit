---
name: blender-character-import
description: Importiere Figuren und Animationen (FBX/GLB), die der Nutzer selbst heruntergeladen hat, mit Herkunfts- und Lizenzangabe im Asset-Manifest, Skalierungs-, Achsen- und Rig-Prüfung. Nutze dies für Dateien aus einem vom Nutzer genannten Ordner, nicht zum Beschaffen von Dateien.
---

# Geprüfter Figurenimport (selbst heruntergeladene Dateien)

Dieser Skill importiert nur lokale Dateien, die der Nutzer selbst beschafft hat, zum Beispiel aus einem Figuren-Dienst, einer Bibliothek oder eigener Produktion. Der Download ist Sache des Nutzers, auch bei Diensten mit Konto wie Mixamo. Keine Browser-Automatisierung, keine Anmeldung, keine Zugriffstoken, keine Beschaffung im Namen des Nutzers. Fehlt die Datei, den Nutzer nach dem Ordner fragen und die Nutzungsbedingungen des Anbieters beim Nutzer belassen.

## Ablauf

1. **Datei und Herkunft klären.** Der Nutzer nennt den Ordner und die Datei (`.fbx` oder `.glb`). Anbieter, Quell-URL und Lizenz bzw. Nutzungsbedingungen beim Nutzer erfragen; ohne diese Angaben nicht importieren. Bedingungen mit Weitergabeverbot (zum Beispiel Konto-Dienste) im Manifest festhalten, die Quelldatei nicht im Framework-Paket verteilen.
2. **Import mit dem Setup-CLI:**

```text
import-character --project ROOT --file ABSOLUTE_FBX_OR_GLB --asset UNIQUE_ID --fps 24 --provider ANBIETER --license "LIZENZ/BEDINGUNGEN" --license-url URL --source-url URL --character NAME --clip "CLIPNAME"
```

`--license-url`, `--source-url`, `--character` und `--clip` sind optional, `--provider` und `--license` Pflicht. Der Adapter bewahrt das Original samt Hash, importiert in einer eigenen Blender-Instanz (FBX mit `automatic_bone_orientation=False`), legt einen Manifest-Eintrag mit `acquired_by: user` an, packt die Datei und öffnet sie erneut. Eine bereits vergebene Asset-ID wird abgelehnt.

3. **Skalierung und Achsen prüfen.** Im Validierungsbericht `dimensions_m`, `scale_plausible` und `up_axis_is_z` lesen. Menschliche Figuren liegen typischerweise bei 1,5 bis 2 m. Bei 100-facher Abweichung (Zentimeter-Export) Einheiten- oder Skalierungsfaktor bewusst korrigieren und dokumentieren, nicht stillschweigend anwenden. Blickrichtung und Aufrichtung zusätzlich im Bild prüfen.
4. **Rig-Check.** Der Adapter erwartet genau eine Armature. Prüfen: Wurzelknochen (`root_bone`), Hüftknochen (`hip_bone`), Knochenzahl, Anzahl der Meshes, ob eine aktive Action existiert (`has_action`) und bei Animation die Hüftpositionen an Anfang, Mitte und Ende. Der Prüfbericht ersetzt keine Sicht-Prüfung von Sohlenkontakt, Hautdeformation und Materialien. Hat die Datei Root Motion, keine zweite Ortsbewegung aufaddieren. Action-Slots in Blender 5 verwenden; alte `Action.fcurves`-Annahmen nicht übernehmen.
5. **Übergabe.** Für Rigify-Steuerrig, IK-Korrektur oder Wiggle-Bakes weiter mit [blender-rig-tools](../blender-rig-tools/SKILL.md), für Bewegungsqualität mit [blender-animation-quality](../blender-animation-quality/SKILL.md). Ein importiertes FK-Skelett ist kein fertiges Steuerrig; Retargeting praktisch nachweisen, Knochenumbenennung allein genügt nicht.

## Grenzen

Nur Armature mit höchstens einer aktiven Action wird von diesem Adapter unterstützt. Animationsdateien ohne Figur, mehrere Armatures und komplexe Mehrfachimporte separat diagnostizieren. Quelldateien bleiben Projektassets; die Lizenz im Manifest erhalten.
