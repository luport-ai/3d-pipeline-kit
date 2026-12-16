# Luport 3D Pipeline – Framework-Entwicklung

Dieses Repository enthält ausschließlich Quellen, Skills, Installer, Tests und Dokumentation des Frameworks. Es ist kein Produktionsprojekt für Blender-Shots.

- Framework-Quellen liegen unter `skills/`; diese bearbeiten, keine installierten Kopien.
- Der benutzerweite Einstieg wird unter `bootstrap/3d-pipeline-install/` entwickelt.
- Assets, Aufträge, Blender-Profile, Downloads und Renderausgaben gehören in ein separates Zielprojekt. Das Framework nicht für Tests in seine eigene Repositorywurzel installieren.
- Installer-Tests mit `python3 -m unittest discover -s tests -v` ausführen. Blender-Integrationstests in einem separaten temporären Zielprojekt durchführen.
- Release-Paket mit `python3 scripts/package_framework.py` bauen. Generierte ZIPs/Prüfsummen und lokale Arbeitsdaten sind Git-ignoriert und werden nicht committed.
- Beim Ändern von Projektstruktur oder CLI auch Skills, Vorlagen und Dokumentation aktualisieren. Nutzereigene Dateien und Konfigurationen erhalten.
- Aktivierung, konkrete Funktionstests und visuelle Qualität getrennt bewerten. Bekannte Versionsfehler nicht als funktionierende Integrationen darstellen.
- Keine Zugangsdaten, Browserprofile, proprietären Asset-Downloads oder maschinenspezifischen MCP-Konfigurationen versionieren.
