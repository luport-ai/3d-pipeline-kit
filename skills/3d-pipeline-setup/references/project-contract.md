# Projektkonventionen

Alle Pfade in JSON-Dateien sind relativ zur Projektwurzel. Groß-/Kleinschreibung ist verbindlich: `Assets`, `Content`, `3d-pipeline-kit`. Vorhandene andere Workflows erhalten.

```text
Projekt/
  Assets/
    manifest.json                         # wiederverwendbare Bibliothek
    original/ASSET_ID/                    # unveränderte Downloads
    prepared/ASSET_ID/                    # geprüfte Ableitungen
  Content/
    AUFTRAG_ID/
      job.json                           # Auftrag und zugehörige Shots
      brief.md                           # Briefing und Entscheidungen
      scenes/SC01/shots/SH01/
        shot.json                        # FPS, Frames, Assets, Renderhistorie
        shot.md                          # Handlung, Kamera, Kontakte
        workfiles/SH01_v001.blend
        scripts/                         # reproduzierbarer Szenenaufbau
        cache/                           # auftragsbezogene Simulation
        reviews/                         # Bilder und visuelle Bewertung
        renders/v001-ID/                 # Eingaben, PNGs, MP4, Prüfung
      delivery/                          # auf Wunsch transportables Auftragspaket
  3d-pipeline-kit/
    project.json                         # Hostparameter und Shot-Register
    installation.json                    # verwaltete Skill-Dateien/Hashes
    reports/                             # System-/Installationstests
    runtime/                             # lokale Programmeinstellungen/Add-ons
  .agents/skills/                         # installierte Produktions-Skills
```

Ein Auftrag bündelt eine Nutzeranfrage mit einem oder mehreren Shots. Eine Szene ist eine erzählerische Einheit; ein Shot eine ungeschnittene Kameraaufnahme. Neue Aufträge mit sinnvoller ID wie `WALDLICHTUNG_001` unterscheiden. Eine Überarbeitung bleibt beim selben Auftrag und Shot und erhält neue Dateiversionen. `MAIN` ist nur der CLI-Rückfall für kleine bestehende Abläufe; bei neuen Aufträgen `--job` explizit angeben.

Neue Shots: `new-shot --project ROOT --job WALDLICHTUNG_001 --scene SC01 --shot SH01 --seconds 8 --fps 24`. Der Auftrag wird bei Bedarf mit angelegt; vorhandene Shots werden nicht überschrieben. Framebereich ist inklusiv: 1–192 bei acht Sekunden und 24 fps.

Downloads zuerst in `Assets/manifest.json` suchen. Wiederverwendbares Material einmalig mit Quelle, Lizenz und Hash katalogisieren. `shot.json.assets` enthält die tatsächlich verwendeten Asset-IDs. Auftragsbezogene Bearbeitungen gehören in den Auftrag; werden sie später wiederverwendbar, zusätzlich als nachvollziehbare Bibliotheksableitung veröffentlichen. Keine stillschweigende Änderung einer gemeinsamen Quelle für mehrere Aufträge.

Die normale Arbeitsstruktur dupliziert gemeinsame Assets nicht. `package-job --project ROOT --job WALDLICHTUNG_001` erzeugt bei Bedarf ein ZIP unter `Content/WALDLICHTUNG_001/delivery/`: Auftragsdateien sowie die im Manifest registrierten Originale/Ableitungen der referenzierten Assets. Cache und frühere Delivery-Pakete bleiben ausgeschlossen. Abhängigkeiten müssen zuvor vollständig katalogisiert oder in der `.blend` gepackt sein. Das Paket garantiert nicht die automatische Erkennung beliebiger unbekannter externer Dateien. Asset-Lizenzen gelten beim Weitergeben weiter; Mixamo-Rohdaten nicht als öffentliche Asset-Bibliothek vertreiben.

Pro `.blend` und Projektmanifest nur ein schreibender Prozess. CLI-Operationen verwenden eine Sperre mit PID. Eine veraltete Sperre nur nach Prüfung des zugehörigen Prozesses entfernen. Rendering arbeitet in einem eigenen Prozess mit eingefrorenen Vorgaben und neuer Ausgabeversion. Quell-`.blend` nicht vom Renderer überschreiben.

Workflow: Auftrag → Assets → Blocking → Bewegung → Vorschau → gezielte Korrektur → Render → technische und visuelle Prüfung. Ein Demo-Würfel oder Importtest ist keine fertige Figurenanimation. Der Ordner `Content/TESTS/` enthält ausdrücklich technische Referenztests, keine angenommenen Produktionsaufträge.

Auf einem anderen Rechner Hostpfade und `runtime/` neu einrichten; Assets/Content sind portabel, wenn ihre Abhängigkeiten vollständig sind.
