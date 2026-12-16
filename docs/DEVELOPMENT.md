# Framework entwickeln und veröffentlichen

## Repository und Zielprojekte

Dieses Git-Repository ist die Quelle des Frameworks. Hier liegen keine Produktionsassets, Aufträge, Renderausgaben oder aktiven Blender-Profile. Solche Daten entstehen erst im ausdrücklich gewählten Zielprojekt.

```text
3d-pipeline-kit/                         # dieses Quellrepository
  .codex-plugin/plugin.json          # Plugin-Metadaten
  AGENTS.md                         # Regeln für die Framework-Entwicklung
  install.py                        # CLI-Einstieg
  skills/                           # neun Produktions-Skills und Helfer
  bootstrap/3d-pipeline-install/     # Quelle des benutzerweiten Einstiegs
  scripts/                          # Paketbau und Benutzerinstallation
  tests/                            # automatisierte Installer-Tests
  docs/                             # Entwicklung und Prüfbericht
  README.md
  SETUP.md
```

Die in der Produktionsanleitung beschriebenen `Assets/`, `Content/` und `3d-pipeline-kit/runtime/` gehören **in das Zielprojekt**. Für temporäre Entwicklungstests kann ein Verzeichnis außerhalb dieses Repositorys verwendet werden. Lokale Versuchsdaten gehören nicht ins Repository; historische Hostpfade nicht als aktive Konfiguration übernehmen.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Für echte Blender-Tests einen eigenen Zielordner anlegen, dorthin installieren und anschließend `doctor`, `addons`, MCP-Probe und `smoke-test --render` ausführen. Siehe [Host-Anleitung](../skills/3d-pipeline-setup/references/host-setup.md). Blender und externe Downloads sind für die schnellen Installer-Tests nicht erforderlich.

## Paket und Benutzer-Skill bauen

```bash
python3 scripts/package_framework.py
python3 scripts/install_bootstrap.py
python3 scripts/install_bootstrap.py --apply
```

Der Build erzeugt `bootstrap/3d-pipeline-install/assets/framework.zip` samt SHA-256 sowie `outputs/3d-pipeline-kit-0.1.0.zip`. Diese Dateien sind generierte lokale Buildprodukte und werden nicht in Git versioniert. Nach einem frischen Clone vor der Benutzerinstallation zuerst den Build ausführen. Der direkte Projekteinstieg `python3 install.py install --project /absoluter/zielpfad --apply` benötigt keinen vorherigen ZIP-Build.

Der Paketbau verwendet eine Positivliste der Quellverzeichnisse. Produktionsdateien, lokale Codex-Konfigurationen, Kontodaten und fremde Assets gehören nicht ins Paket. Der Benutzer-Skill enthält nach dem Build ein eigenständiges Archiv; seine installierte Fassung bleibt unabhängig vom Speicherort dieses Quellrepositorys.

## Git

Änderungen an Quellen, Tests und Dokumentation gemeinsam prüfen und committen. Vor dem Push `git status`, `git diff --cached --stat` und die Tests kontrollieren. Keine erzwungenen Pushes oder History-Änderungen ohne konkreten Auftrag. Das Repository ist öffentlich vorgesehen; deshalb dürfen keine lokalen Daten, Zugangsdaten oder Assets mit Weitergabebeschränkung hineingelangen.
