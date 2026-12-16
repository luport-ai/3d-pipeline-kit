---
name: blender-lookdev
description: Bereite importierte Blender-Assets, Materialien und einfache Beleuchtung für reproduzierbare Vorschauen vor. Nutze dies für Lookdev und Texturprobleme nach dem Blocking.
---

# Assets und Licht für Vorschauen

Lies Shot-Stil, Kamera und Asset-Manifest. Der geprüfte Basisweg ist Poly-Haven-glTF mit Abhängigkeiten, anschließend Packen und Wiederöffnen über `prepare-asset` im Setup-CLI. In Hintergrundprozessen lädt Blender Bilder verzögert: `image.has_data == False` allein beweist keine fehlende Datei. Dateipfad bzw. gepackte Daten, erfolgreiche Dekodierung und tatsächliche Materialverwendung prüfen.

Base Color gewöhnlich sRGB, Normal-/Roughness-/Metallic-Daten Non-Color. Bei kombinierten Kanalbildern deren konkrete Kanalbelegung aus dem Import/Quellasset übernehmen; nicht jedes Graustufenbild in denselben Shader-Eingang stecken. Normal-Map-Konvention OpenGL/DirectX prüfen. Maße und Materialmaßstab an der Szene messen.

Zuerst ein preiswertes Testbild mit produktiver Kamera rendern. Für CPU-Smoke-Tests ist Cycles mit geringer Auflösung und Samples brauchbar; endgültige Werte anhand Rauschen, Details und Zeitbudget wählen. Szene/Renderer/Farbmanagement sowie Lichtwerte im Arbeitsstand speichern. Ein Clay-Test belegt keine fotorealistische Materialqualität.

Node Wrangler ist ein optionales UI-Hilfsmittel. `gui-test` im Setup-CLI prüft den Textur-Setup-Operator in einem separaten echten Shader-Editor und dokumentiert Nodes, Verbindungen und Screenshot. Die Pipeline kann Shader über die Blender-API erstellen und vorhandene importierte Shader verwenden, ohne ein Editorfenster für einen kontextabhängigen UI-Operator vorauszusetzen.

Ergebnis aus tatsächlichem Render beurteilen: fehlende Texturen, falsche Normals, ausgebrannte Flächen, Maßstab, Schattenkontakt und Lesbarkeit. Licht-/Materialkorrekturen versionieren. Erst danach den vollständigen Shot mit `blender-render-delivery` ausgeben.
