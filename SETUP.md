# Luport 3D Pipeline – Setup und Arbeitsablauf für hochwertige Animationen

Stand: 16. September 2026 · Version 0.1.0 · Aufbau- und Arbeitsdokument

> Dieses Dokument beschreibt die Einrichtung von **Zielprojekten**. Das Quellrepository selbst enthält ausschließlich Entwicklungs- und Installationsmaterial. Produktionsdaten und lokale Testprofile wurden ausgelagert; siehe [Entwickleranleitung](docs/DEVELOPMENT.md).

## 1. Ziel und aktueller Stand

Dieses Projekt soll ein wiederverwendbares Setup bereitstellen, mit dem Codex über MCP Blender steuert und hochwertige Animationen produziert. Dazu gehören geeignete Figuren-Rigs, Bewegungsdaten, Szenen-Assets, kontrollierbare Effekte und nachvollziehbare Arbeitsschritte.

**MCP stellt die Verbindung her. Die Bild- und Bewegungsqualität entsteht durch geeignete Ausgangsdaten, Inszenierung, Animation, Beleuchtung und Prüfung.** Ein erfolgreich ausgeführter Tool-Aufruf ist noch kein gelungenes Bild.

Die Anleitung unterscheidet:

| Kennzeichnung | Bedeutung |
|---|---|
| Lokal geprüft | In dieser Arbeitsumgebung konkret beobachtet oder ausgeführt |
| Dokumentiert | Durch Hersteller- oder Projektdokumentation beschrieben; hier nicht vollständig getestet |
| Vorgeschlagen | Arbeitsweise für dieses Projekt, noch anhand realer Aufträge zu verbessern |
| Offen | Installation, Kompatibilität oder Funktionsprüfung steht aus |

Aktueller praktischer Stand: Das portable Framework ist umgesetzt; der Einstieg ist [README.md](README.md), der laufende Nachweis [docs/TEST_REPORT.md](docs/TEST_REPORT.md). Neun Produktions-Skills, Installer, Projektprofile, MCP-Test, Asset-Import und versionierte Renderausgabe sind vorhanden. Die frühere Planfassung ist damit teilweise umgesetzt; offene Qualitäts- und Kompatibilitätspunkte bleiben ausdrücklich markiert.

Blender 5.2.2 LTS und Blender-Lab-MCP 1.0.3 wurden zusammen geprüft. Als Testdatei diente ein Mixamo-FBX (CH31_NONPBR + Unarmed Walk Forward, 24 fps, With Skin); sie wurde lokal vorliegend importiert und wieder geöffnet. Adobe-Control-Rig 1.11.11 scheitert an `bpy.app.version_char`, Rokoko 1.4.3 im Retargeting an `Action.fcurves`. Beide gelten nicht als produktionsbereit. Die kostenlose Basis verwendet die kompatiblen Erweiterungen und direkten FBX-Import.

**Kostenrahmen:** Das empfohlene Setup verwendet ausschließlich dauerhaft kostenlos nutzbare Funktionen und Assets. Kostenpflichtige Produkte und Abos bleiben als Vergleich aufgeführt, einschließlich Kosten und Lizenzmodell (Abschnitt 4.9); sie sind keine geplanten Anschaffungen. Kostenlose Testphasen zählen nicht zum kostenlosen Setup. „Open Source“ allein bedeutet nicht, dass ein fertiges Produkt kostenlos erhältlich ist.

## 2. Architektur: Welche Komponente übernimmt was?

```mermaid
flowchart LR
    U[Auftrag und Referenzen] --> C[Codex als MCP-Client]
    S[Skills und Projektwissen] --> C
    C --> M[Passender Blender-MCP-Server]
    M --> A[Zugehöriges Blender-Add-on]
    A --> B[Blender: Szene, Rig, Animation, Render]
    Q[Vom Nutzer geladene Figuren und Asset-Quellen] --> L[Lokale, dokumentierte Bibliothek]
    L --> B
    B --> P[Vorschau und Qualitätsprüfung]
    P --> C
```

| Baustein | Aufgabe |
|---|---|
| MCP-Client | Führt den Dialog und ruft verfügbare Werkzeuge auf |
| MCP-Server | Übersetzt Werkzeugaufrufe in die unterstützten Blender-Operationen |
| Blender-Add-on | Verbindet die laufende Blender-Instanz mit dem Server |
| Animations-Add-on | Ergänzt beispielsweise Rig-Steuerung oder Bewegungsübertragung |
| Skill | Beschreibt, wie eine wiederkehrende Aufgabe bearbeitet und geprüft wird |
| Asset-Bibliothek | Hält Modelle, Bewegungen, Materialien und Herkunftsdaten bereit |

Ein Add-on bekommt durch seine Installation nicht automatisch eigene MCP-Werkzeuge. Für die Automatisierung braucht es eine erreichbare Python-Schnittstelle, geeignete Operatoren oder eine gezielte Erweiterung des MCP-Servers.

## 3. Blender über MCP verbinden

### 3.1 Den Verbindungsweg festlegen

**Für lokale Produktion ist Codex mit lokalem Blender der bevorzugte Einstieg.** Codex unterstützt lokale STDIO-Server und HTTP-Server. Die Konfiguration kann über die CLI oder `config.toml` erfolgen. Web-Clients übernimmt diese lokale Konfigurationsdatei nicht. [OpenAI: MCP-Konfiguration](https://developers.openai.com/codex/mcp)

Für Web-Clients beschreibt OpenAI einen separaten Weg über Developer Mode und einen erreichbaren Remote-MCP-Server mit SSE oder Streaming HTTP. Kontoverfügbarkeit und Verwaltungsrichtlinien sind vor der Einrichtung zu prüfen. Ein lokaler Blender-TCP-Port ist keine solche MCP-HTTP-Adresse. [OpenAI: Developer Mode](https://developers.openai.com/api/docs/guides/developer-mode)

**Projektentscheidung:** Zuerst lokal zuverlässig arbeiten. Eine Web-Anbindung ist eine spätere Integrationsaufgabe mit passendem Transport, Authentifizierung und kontrolliertem Zugang. Den Blender-Steuerport nicht einfach öffentlich freigeben.

### 3.2 Zwei verschiedene Blender-MCP-Projekte auseinanderhalten

| Lösung | Einordnung | Verwendung im Projekt |
|---|---|---|
| [Blender Lab MCP](https://www.blender.org/lab/mcp-server/) | Offizielles Blender-Lab-Projekt; eigenes Add-on und eigener Server | Bevorzugte Grundlage; Add-on liegt im Kit gepinnt vor |
| [ahujasid/mcp-for-blender](https://github.com/ahujasid/mcp-for-blender) | Community-Projekt, früher unter `blender-mcp` erreichbar | Alternative mit dokumentierten Asset-Integrationen |

**Server und Blender-Add-on müssen aus demselben kompatiblen Projektstand stammen.** Ähnliche Namen sind kein Kompatibilitätsnachweis. Nicht versehentlich ein Community-Paket mit dem Blender-Lab-Add-on kombinieren.

Das Community-Projekt beschreibt unter anderem Poly-Haven-, Sketchfab- und Poly-Pizza-Anbindungen. Diese Funktionen gehören nicht automatisch zum offiziellen Blender-Lab-Server. Seine Dokumentation beschreibt außerdem eine Telemetrie-Einstellung; diese vor einer Einführung bewusst prüfen. [Community-Dokumentation](https://github.com/ahujasid/mcp-for-blender)

### 3.3 Offizielles Blender-Lab-Add-on einrichten

**Dokumentiert, vorhandene Installation lokal identifiziert:**

1. Blender 5.1 oder neuer verwenden und vorhandene Arbeit speichern.
2. Auf der [Blender-Lab-Seite](https://www.blender.org/lab/mcp-server/) das passende Add-on herunterladen.
3. ZIP über Blenders Erweiterungsverwaltung mit „Install from Disk“ installieren und aktivieren. Alternativ den angebotenen Installationslink hineinziehen; laut Blender ist der Drag-and-drop-Schritt zweimal nötig: Repository hinzufügen, dann Add-on installieren.
4. In den Add-on-Einstellungen Host, Port und Startzustand prüfen. Die hier installierte Erweiterung verlangt erlaubten Online-Zugriff zum Starten ihres Servers.
5. Den zugehörigen MCP-Server nach den [offiziellen Setup-Anweisungen](https://projects.blender.org/lab/blender_mcp/wiki/Setup) installieren. Blender bietet auch MCP-Bundles an; deren Import ist vom verwendeten Client abhängig.

Die Setup-Unterseite war bei der Recherche hinter einer Browserprüfung nicht vollständig lesbar. Deshalb enthält diese Fassung bewusst keinen als getestet ausgegebenen Installationsbefehl für den offiziellen Server.

### 3.4 MCP-Server in Codex registrieren

Die folgende Syntax wurde mit der lokalen CLI-Hilfe abgeglichen. `SERVER_STARTPROGRAMM` und `SERVER_ARGUMENTE` müssen durch das tatsächliche Startprogramm und dessen Argumente aus dem gewählten Server-Setup ersetzt werden:

```bash
codex mcp add blender-lab -- SERVER_STARTPROGRAMM SERVER_ARGUMENTE
codex mcp list
```

Alternativ dieses **Konfigurationsmuster** in die bestehende Codex-Konfiguration integrieren, ohne andere Einträge zu überschreiben:

```toml
[mcp_servers.blender-lab]
command = "/absoluter/pfad/zum/server-startprogramm"
args = [] # Hier die Argumente des gewählten Servers eintragen.
startup_timeout_sec = 60
tool_timeout_sec = 120
```

Dies ist keine fertige Serverinstallation. Nach Änderungen die MCP-Verbindung im Client neu laden; in der Codex-Terminaloberfläche zeigt `/mcp` den Zustand. [Konfiguration und Diagnose](https://developers.openai.com/codex/mcp)

### 3.5 Verbindung durch einen kleinen Auftrag nachweisen

In einer separaten Testdatei:

1. Blender-Version, Szenennamen, Objektliste und aktive Kamera lesen lassen.
2. Einen eindeutig benannten Testwürfel anlegen und seine Position zurücklesen.
3. Kamera auf den Würfel richten und eine kleine Vorschau ausgeben.
4. Testdatei speichern, erneut öffnen und Würfel sowie Kamera prüfen.
5. Versionen, Dateipfad und Ergebnis im Testprotokoll festhalten.

Beispielauftrag:

> Verwende die Blender-MCP-Werkzeuge. Lies zuerst die aktuelle Szene. Erstelle in einer separaten Testdatei einen Würfel namens MCP_TestCube, eine Kamera und ein einfaches Licht. Gib ein Vorschaubild aus und prüfe die gespeicherte Datei. Verändere keine bestehende Produktionsdatei.

Fehler zuerst der richtigen Schicht zuordnen:

| Symptom | Nächster sinnvoller Check |
|---|---|
| Keine Blender-Werkzeuge im Client | MCP-Konfiguration, Serverstart und Client-Neuladen |
| Werkzeuge sichtbar, Blender nicht erreichbar | Blender läuft, Add-on aktiv, Startzustand, Host und Port |
| Protokoll- oder unvollständige Antwortfehler | Passen Add-on und Server zum gleichen Projekt? |
| Einzelne Operation schlägt fehl | Blender-Modus, aktive Auswahl, API-/Add-on-Version, Fehlermeldung |
| Render dauert zu lange | Erst kleines Bild testen; Renderer, Auflösung, Samples und Hardware prüfen |

## 4. Figuren und Animation: sinnvolle Erweiterungen

### 4.1 Selbst heruntergeladene Figuren und Bewegungen (zum Beispiel Mixamo)

[Mixamo](https://www.mixamo.com/#/) liefert humanoide Charaktere, automatische Skelettzuordnung und Bewegungen. Die Website verlangt eine Adobe-Anmeldung; Auswahl und Download macht der Nutzer selbst und beachtet die Nutzungsbedingungen. Das Framework lädt nichts herunter. Die [Adobe-Anleitung](https://helpx.adobe.com/creative-cloud/help/animate-characters-mixamo.html) beschreibt Auswahl, Einstellungen und Download.

**Vorgeschlagener Einstieg für einen ersten Shot (z. B. `SH010`):** Einen geeigneten erwachsenen Charakter mit Skelett und einen ruhigen Gehclip auswählen. Zuerst genau diesen einen Import testen, dann die zweite Figur und weitere Clips ergänzen.

Empfohlene Arbeitsfolge:

1. Charakter in neutraler Pose mit Mesh und Skelett sichern.
2. Weitere Animationen für denselben Charakter exportieren; Exportformat, Bildrate und Einstellungen dokumentieren.
3. Originaldateien unverändert ablegen und in eine separate Blender-Testdatei importieren.
4. Größe, Ausrichtung, Ruhepose, Actions und Dauer prüfen.
5. Bei passenden Skeletten die Bewegung zuordnen; sonst gezielt retargeten.
6. Erst danach Timing, Laufstrecke und Übergänge für den Shot bearbeiten.

**Root Motion bewusst wählen:** Entweder bewegt der Clip die Figur durch den Raum oder die Ortsbewegung wird zusätzlich gesteuert. Beide Bewegungen unkontrolliert zu addieren führt zu falscher Strecke und Fußrutschen. Bei „In Place“ müssen Geschwindigkeit und Schrittlänge zusammenpassen.

### 4.2 Offizielles Mixamo-Control-Rig für Blender

Das [Adobe-Mixamo-Add-on](https://www.adobe.com/products/substance3d/plugins/mixamo-in-blender.html) erstellt für geeignete Mixamo-Skelette ein IK-Control-Rig und kann Animationen zwischen Steuer-Rig und Skelett backen.

**Nutzen:** Hände, Füße und Körperhaltung nachbearbeiten, statt viele einzelne Skelettknochen direkt zu animieren. Für einen Sitz-Shot betrifft das Sitzhaltung, Bodenkontakt und Blickrichtung.

**Grenze:** Das Add-on ersetzt die Asset-Suche und den Download nicht. Version 1.11.11 ist lokal mit Blender 5.2.2 nicht kompatibel (`bpy.app.version_char` fehlt). Erst an einer Kopie mit einem einzelnen Charakter testen: Rig erzeugen, eine Pose ändern, Animation backen, Datei erneut öffnen.

### 4.3 Rokoko zum Übertragen von Bewegungen

Das [Rokoko-Blender-Plugin](https://support.rokoko.com/hc/en-us/articles/4410463481489-Retargeting-an-animation-in-Blender-Plugin-1-1-and-above) kann Bewegungen eines Quellskeletts auf ein Zielskelett übertragen. Die Dokumentation bezeichnet diese Retargeting-Funktion als ohne Premium-Konto nutzbar; andere Rokoko-Dienste getrennt bewerten.

Arbeitsfolge: Quell- und Zielrig laden, passende Referenzposen einstellen, Knochenzuordnung prüfen, Größenunterschiede behandeln, übertragen und anschließend insbesondere Hüfte, Schultern, Hände und Füße kontrollieren. Automatische Zuordnung immer am Resultat überprüfen.

**Projektentscheidung:** Nur einsetzen, wenn unterschiedliche Skelette tatsächlich eine Übertragung erfordern. Version 1.4.3 wurde praktisch getestet: Registrierung funktioniert, Retargeting scheitert an der entfernten `Action.fcurves`-API.

### 4.4 Rigify für eigene wiederverwendbare Figuren

[Rigify](https://developer.blender.org/docs/features/animation/rigify/) erzeugt Rigs aus konfigurierbaren Vorlagen. Es ist ein Kandidat für eine eigene Mannequin-Bibliothek mit kontrollierbaren Proportionen und wiederverwendbaren Posen.

Rigify erstellt nicht automatisch einen überzeugenden Gang. Die Projektbibliothek soll zusätzlich geprüfte Sitz-, Stand-, Kontakt- und Endposen sowie geeignete Bewegungsclips enthalten. Ein eigener Rigify-Aufbau und ein Mixamo-Control-Rig sind alternative Ausgangspunkte; ihre Animationsdaten sind nicht ohne Prüfung austauschbar.

### 4.5 Keine automatisierten Mixamo-Downloads

Eine offiziell dokumentierte öffentliche Mixamo-API gibt es nach unserem Kenntnisstand nicht. Community-Werkzeuge, die den Dienst per Browserautomatisierung oder mit gespeicherten Anmelde-Token bedienen, werden hier bewusst nicht eingesetzt, weil sie nicht mit den Nutzungsbedingungen des Anbieters vereinbar sein dürften. Der Nutzer lädt Dateien selbst herunter; der Skill `blender-character-import` übernimmt sie aus einem genannten Ordner und erfasst Herkunft und Lizenz im Manifest. Zugangsdaten und Browserprofile gehören nicht in Asset-Manifeste oder das Projekt-Repository.

### 4.6 Weitere Empfehlungen für Menschen, Tiere, Kreaturen und Objekte

Recherche: 16. September 2026. Die folgenden Erweiterungen sind **Empfehlungen und Prüfkandidaten**, keine lokal nachgewiesenen Integrationen. Entscheidend sind ein zur Anatomie passendes Rig, gute Ausgangsbewegungen und überprüfte Kontakte. Ein Rig erzeugt allein noch keine überzeugende Animation.

| Werkzeug | Einsatzzweck | Einordnung |
|---|---|---|
| [Auto-Rig Pro](https://www.lucky3d.fr/auto-rig-pro/doc/auto_rig.html) | Steuerbare Rigs für Menschen und Vierbeiner; anpassbare Gliedmaßen für Kreaturen. Die Dokumentation beschreibt auch zusätzliche Gelenke für zehengängige Beine, etwa bei Hunden oder Dinosauriern. | Kostenpflichtige Vergleichsoption, nicht Teil des kostenlosen Setups; Preis in 4.9. Zuerst ein Beispielrig testen; ungewöhnliche Anatomie und Hautgewichtung brauchen Nacharbeit. |
| [Rigify](https://developer.blender.org/docs/features/animation/rigify/) | Kostenlose Grundlage für eine eigene Bibliothek modularer Figuren-Rigs. | Bevorzugte kostenlose Basis; Steuerungen und Referenzposen dokumentieren. |
| [Animation Layers](https://superhivemarket.com/products/animation-layers/docs) | Gehbewegung als Basis behalten und Haltung, Kopfwendung oder andere Korrekturen auf getrennten Ebenen bearbeiten; Ergebnis anschließend backen. | Kostenpflichtige Vergleichsoption (4.9). Anbieter nennt Blender 3.2–5.1; 5.2.2 ist damit noch nicht bestätigt. NLA-Struktur und Blend-Modi bewusst verwenden. |
| [Wiggle Bones von Hans-xwh](https://github.com/Hans-xwh/wiggle-bones) | Nachschwingen von Ohren, Schweifen, Fühlern oder angehängten Teilen über dynamische Knochen; Kollisionen und Backen verfügbar. | Kostenlos, GPL. Entwickler zielt auf Blender 5.0 und neuer; lokaler Test bleibt erforderlich. Für sekundäre Bewegung, nicht als Ersatz für gezielt animierte Schritte oder Flügelschläge. |
| [Faceit](https://faceit-doc.readthedocs.io/en/beta/) | Gesichtsausdrücke und passende Shape Keys für menschliche oder stilisierte Gesichter. | Kostenpflichtige Vergleichsoption (4.9). Für einfache Shots nicht erforderlich. Kostenloser Ansatz: eigene Shape Keys und Gesichtssteuerungen in Blender. |
| [Ragdoll Dynamics](https://learn.ragdolldynamics.com/releases/blender/2024.02.29/) | Physikalisch unterstützte Bewegung und Kontakte, etwa bei Stürzen, Stößen oder schwer wirkenden Körpern und Requisiten. | Kostenpflichtige Vergleichsoption (4.9). Separater Ragdoll Core und Lizenz erforderlich; kein automatisch natürlicher Gehgenerator. |

**Konkrete Versionsgrenze:** Die [Ragdoll-Downloadseite](https://learn.ragdolldynamics.com/blender/download/) nennt Windows/Linux und Blender 3.4–5.0. Das passt noch nicht zum hier erfassten Blender 5.2.2. Ein älteres Blender für Ragdoll wäre außerdem getrennt vom hier dokumentierten Blender-Lab-MCP zu betrachten, dessen Mindestversion 5.1 ist. Zuerst gemeinsame Kompatibilität nachweisen oder einen ausdrücklich getrennten Export-/Import-Arbeitsablauf testen.

### 4.7 Auswahl nach Motiv und sinnvoller Ausbau

| Motiv | Vorgeschlagener Arbeitsablauf | Wichtigster Qualitätscheck |
|---|---|---|
| Mensch | Passendes Rig → Mixamo/Mocap oder Keyframes → nötigenfalls Retargeting → Korrekturen | Fußkontakt, Gewichtsverlagerung, Sitzkontakt und kontrollierter Stopp |
| Hund, Pferd, anderes vierbeiniges Tier | Anatomisch passendes Rig → artspezifischer Bewegungsclip oder animierter Gang → sekundäre Bewegung | Richtige Schrittfolge, Schulter-/Beckenbewegung und Bodenkontakte |
| Drache oder anderes Fantasiewesen | Körperbau festlegen → modulare Gliedmaßen und eigene Steuerungen → primäre Bewegung animieren → Schweif/Anhänge ergänzen | Funktionierende Gelenke, verständliche Gewichtsverteilung, kontrollierte Flügelbewegung |
| Requisit, Tür, Maschine | Keyframes, Constraints und Drivers; bei Bedarf Physik | Richtiger Drehpunkt, nachvollziehbare Beschleunigung, Kontakt ohne Durchdringung |
| Fahrzeug oder fliegendes Objekt | Kurvenpfad und ausgerichtete Objektsteuerung; Details separat animieren | Geschwindigkeit, Orientierung und passende Radrotation bzw. Neigung |

Für einfache Objektbewegungen zunächst Blenders vorhandene Werkzeuge nutzen. Beispielsweise lässt [Follow Path](https://docs.blender.org/manual/en/5.0/animation/constraints/relationship/follow_path.html) ein Objekt einer Kurve folgen. Ein zusätzlicher Bewegungs-Add-on-Kauf ist dafür nicht nötig.

**Empfohlene Reihenfolge für das kostenlose Setup:**

1. Rigify als Standard für eigene Figuren prüfen; für vorhandene Mixamo-Skelette alternativ das kostenlose Adobe-Control-Rig testen.
2. Einen menschlichen Geh-/Stopp-Test und eine Sitzpose fertigstellen. Vom Nutzer selbst heruntergeladene Clips (zum Beispiel von Mixamo) als kostenlose Bewegungsquelle verwenden; Rokoko nur mit seiner kostenlosen Retargeting-Funktion einsetzen.
3. Korrekturen und Übergänge mit Blenders NLA Editor, Graph Editor, Constraints und eigenen Steuerungen bearbeiten.
4. Einen Vierbeiner mit passendem Rig und artspezifischer Bewegung als zweiten Referenzfall aufbauen.
5. Wiggle Bones an einer Schweifkette testen; Simulation backen und nach erneutem Öffnen prüfen.
6. Gesichtsanimation zunächst mit eigenen Shape Keys; Objektphysik mit Blenders Rigid Body, Cloth und bei Bedarf Flüssigkeitssimulation aufbauen.

### 4.8 Was Skills und MCP für diese Erweiterungen leisten müssen

Add-on-Installation bedeutet noch keine zuverlässige Steuerbarkeit durch MCP. Für jedes ausgewählte Werkzeug einen kleinen Adapter und Testfall entwickeln: verfügbare Operatoren/Eigenschaften erfassen, Voraussetzungen wie Modus und Auswahl setzen, Ergebnis zurücklesen, speichern und prüfen. Erst nach erfolgreichem Test konkrete Python-Aufrufe als wiederverwendbaren Ablauf festhalten.

Geplante Skill-Aufgaben:

- **Rig prüfen:** Anatomie, Maßstab, Referenzpose, Steuerknochen und Testposen erfassen.
- **Bewegung übertragen und korrigieren:** Knochenzuordnung, Root Motion, Kontaktphasen und Übergänge dokumentieren; Originalbewegung erhalten.
- **Sekundäre Bewegung backen:** Knochenketten, Kollisionsobjekte, Vorlauf und Cache-/Bake-Einstellungen verwalten.
- **Animation prüfen:** Vorschau aus Kamera und Seitenansicht ausgeben; Fußrutschen, Durchdringungen, Sprünge und deformierte Gelenke gezielt kontrollieren.

Diese Aufgaben ergänzen die vorhandenen Koordinations- und Asset-Skills als Entwicklungsplan. Sie gelten erst nach Umsetzung und Prüfung als verfügbare Skills. Pro Test Blender-/Add-on-Version, Testdatei und Ergebnis festhalten; eine gute sichtbare Bewegung ist zusätzlich zur technisch erfolgreichen Ausführung erforderlich.

### 4.9 Kostenvergleich: kostenlose Basis und kostenpflichtige Alternativen

Preisrecherche: **16. September 2026**. Angezeigte Listenpreise in **US-Dollar**, ohne Umrechnung. Region, Steuern und Rabatte können den Endpreis verändern. Eine Kauflizenz und der Zeitraum für Updates/Support sind getrennte Angaben. Nicht bestätigte Konditionen sind ausdrücklich offen.

| Angebot | Preis / Abrechnung laut Quelle | Einordnung und kostenlose Alternative |
|---|---|---|
| Rigify und Blender-Bordmittel | 0 USD | Basis für Rigging, Keyframes, NLA, Shape Keys, Constraints und Physik |
| Wiggle Bones (Hans-xwh) | 0 USD, GPL | Kostenlose sekundäre Knochenbewegung; [Quellcode](https://github.com/Hans-xwh/wiggle-bones) |
| Mixamo und Adobe-Control-Rig | 0 USD; Adobe-Konto für Mixamo | Humanoide Figuren und Bewegungen; kein allgemeiner Tieranimationsdienst. [Adobe-FAQ](https://helpx.adobe.com/creative-cloud/faq/mixamo-faq.html) |
| Rokoko-Retargeting im Blender-Plugin | 0 USD für diese Funktion | Kostenpflichtige Capture-, Streaming- oder Studio-Angebote sind nicht vorausgesetzt. [Funktionsbeschreibung](https://support.rokoko.com/hc/en-us/articles/4410463481489-Retargeting-an-animation-in-Blender-Plugin-1-1-and-above) |
| [Auto-Rig Pro](https://superhivemarket.com/products/auto-rig-pro/docs) | Lite 25 USD; Full 50 USD als Kauf. 12 Monate Updates/Support enthalten; weitere 12 Monate laut Angebot 25 % des Produktpreises | Nur Vergleich. Kostenlos: Rigify; Remap ist Bestandteil von Full, nicht Lite |
| [Animation Layers](https://superhivemarket.com/products/animation-layers/docs) | Einzelplatz 30 USD; Studio bis 10 Plätze 200 USD als Kaufangebot. Laufzeit künftiger Updates hier nicht bestätigt | Nur Vergleich. Kostenlos: Blenders NLA und Graph Editor, mit mehr eigener Einrichtung |
| [Faceit](https://superhivemarket.com/products/faceit) | 1.8: 78 USD; 2.3: 99 USD; 2.3 Studio (2–9 Plätze): 289 USD als Kaufangebote. Updatekonditionen hier offen | Nur Vergleich. Kostenlos: Shape Keys und eigene Gesichts-Rigs; höherer Einrichtungsaufwand |
| [Ragdoll Dynamics](https://ragdolldynamics.com/start/) | Individual ab 99 USD/Jahr; Studio ab 79 USD/Monat je Platz bei jährlicher Abrechnung (= 948 USD/Jahr). Konkrete Lizenzstufe vor Auswahl prüfen | Nur Vergleich. Personal ist nicht kommerziell nutzbar; Gratisangebot ist lediglich 30 Tage Test. Kaufoptionen mit optionalem jährlichem Updateplan werden ebenfalls genannt, ohne hier bestätigten Kaufpreis. Blender-Physik ist eine kostenlose Alternative für Teilaufgaben |
| [FLIP Fluids](https://flipfluids.com/buy/) | Ab 79 USD, Dauerlizenz mit 12 Monaten Updates/Support. Optionale Verlängerung laut Anbieter 25 %; bei 79 USD wären das 19,75 USD | Nur Vergleich. Kostenlose Alternative: Blenders eingebaute Flüssigkeitssimulation. Demo mit Wasserzeichen nicht als Produktionsbasis einplanen |
| [Blendkit / BlenderKit](https://www.blendkit.com/plans/pricing/) | Free 0 USD; Full 3,99 USD/Monat; Business 8,99 USD/Monat, jeweils je Platz und wiederkehrend bei Bezahltarifen | Im Setup ausschließlich Free-Assets. Full nennt Firmen bis 5 Beschäftigte und bis 100.000 USD Jahresumsatz; darüber Business |
| [Poly Haven](https://polyhaven.com/license) | Assets kostenlos, CC0 | Direktdownloads sind Teil des kostenlosen Setups. Das optionale Komfort-Add-on getrennt bewerten: aktueller Preis hier nicht bestätigt; eine [angekündigte Freigabe](https://blog.polyhaven.com/liberating-our-blender-add-on/) ist kein Nachweis, dass der Download bereits kostenlos ist |

**Entscheidung:** Start mit Rigify, Mixamo/Adobe-Control-Rig nach Kompatibilitätsprüfung, kostenlosem Rokoko-Retargeting bei Bedarf, Wiggle Bones sowie Blenders eigenen Animations- und Simulationswerkzeugen. Keine kostenpflichtige Abhängigkeit erforderlich. Die Vergleichstabelle dient der Orientierung, nicht als Einkaufsliste.

## 5. Quellen für Modelle, Materialien, Licht und Effekte

Die folgenden Quellen sind Kandidaten, keine bereits installierten Projektabhängigkeiten. Nur kostenlose Downloads und Funktionen für das Setup auswählen; Bezahltarife stehen zum Vergleich in 4.9. Kontoanforderungen und Asset-Lizenzen jeweils prüfen.

| Quelle / Werkzeug | Geeignet für | Einbindung und praktische Verwendung |
|---|---|---|
| [Poly Haven](https://polyhaven.com/) | HDRIs, PBR-Texturen, Modelle | Download, eigenes Blender-Add-on oder dokumentierte API; zuerst wenige passende Assets importieren |
| [Poly-Haven-API](https://polyhaven.com/our-api) | Automatisierte Asset-Suche und Dateiauswahl | Asset-Lizenz und Bedingungen des API-Dienstes unterscheiden; einen benannten User-Agent und die aktuellen API-Vorgaben verwenden |
| [Poly-Haven-Add-on](https://docs.polyhaven.com/en/guides/blender-addon) | Arbeit über Blenders Asset Browser | Optionale Komfortanbindung; aktueller Preis offen (4.9). Kostenloser Standard bleibt der direkte Asset-Download |
| [ambientCG](https://ambientcg.com/) | Materialien, HDRIs und Modelle | Vor allem für Oberflächen wie Waldboden, Holz und Mauerwerk; Website nennt CC0 für ihre Assets |
| [Blendkit / BlenderKit](https://github.com/BlenderKit/Blendkit) | Modelle, Materialien, Szenen, HDRIs und weitere Assets | Suche und Import direkt aus dem Add-on; ausschließlich kostenlose Inhalte für das Setup; Bezahltarife siehe 4.9 |
| [Blender Studio](https://studio.blender.org/) | Referenzproduktionen, Figuren und Produktionswissen | Nur frei zugängliche Downloads nutzen; kostenpflichtige Mitgliedschaft nicht voraussetzen. Lizenz pro Inhalt prüfen; ausgewählte Assets auf Eignung für das Zielrig testen |
| [Blender Geometry Nodes](https://docs.blender.org/manual/en/dev/physics/simulation_nodes.html) | Prozedurale Verteilung und eigene Simulationen | Wiederholbare Node-Gruppen für Schutt, Pflanzen oder einfache Bewegungseffekte entwickeln |
| [FLIP Fluids](https://flipfluids.com/features/) | Anspruchsvollere Flüssigkeitseffekte | Kostenpflichtige Vergleichsoption ab 79 USD (4.9). Im kostenlosen Setup Blenders eingebaute Flüssigkeitssimulation nutzen |

### 5.1 So werden externe Assets produktionsfähig

1. Verwendungszweck festhalten: Vordergrund, Hintergrund, Nahaufnahme oder Animation.
2. Quelle, Asset-ID, Urheber und Lizenzbeleg erfassen; „herunterladbar“ nicht mit „beliebig weiterverteilbar“ gleichsetzen.
3. Originale getrennt von bearbeiteten Ableitungen aufbewahren.
4. In einer Importszene Maße, Achsen, Ursprung, Materialzuordnung und Dateiverknüpfungen prüfen.
5. Detailgrad und Texturauflösung am sichtbaren Nutzen im Bild ausrichten.
6. Abhängigkeiten mitführen und eine kurze Import-/Renderprüfung dokumentieren.

Für PBR-Materialien Farbtexturen und Datenmaps unterscheiden: Base Color typischerweise als Farbinformation, Roughness/Metallic/Normal als Daten. Normalmaps über eine passende Normal-Map-Verarbeitung anschließen. Die konkrete Map-Konvention des Downloads prüfen.

### 5.2 Effekte erst nach dem Blocking

Für eine einfache Szene wie eine Waldlichtung sind keine Flüssigkeitssimulationen nötig. Zunächst Raum, Figuren, Kamera und Licht aufbauen. Effekte ergänzen nur, was dem Shot hilft: beispielsweise zurückhaltende Atmosphäre oder bewegte Vegetation.

Simulationen bekommen feste Zeitbereiche, reproduzierbare Einstellungen und eigene Cache-Verzeichnisse. Eine Änderung an Geometrie oder Timing kann einen neuen Bake erfordern. Für Prüfungen kleine Auflösung und geringe Simulationskomplexität verwenden; erst den bestätigten Ablauf aufwendiger berechnen.

## 6. Arbeitsablauf für einen Animationsauftrag

Die folgenden Schritte sind vorgeschlagene Projektpraxis, keine behaupteten Fähigkeiten eines bestimmten Add-ons.

### A. Auftrag in einen Shot-Vertrag übersetzen

Festhalten: Referenzen, Figuren, Raummaße, Handlung, Timing, Kamera, Stil, Ausgabeformat und Einschränkungen. Offene Annahmen markieren. Eine Frage stellen, wenn die fehlende Information eine wesentliche Entscheidung blockiert; unabhängige Arbeiten fortsetzen.

### B. Raum und Posen zuerst

Grobe Geometrie, reale Maßstäbe und Anfangs-/Endposen anlegen. Kameraansicht und mindestens eine ergänzende Perspektive prüfen. Für Sitzposen sind seitliche Ansicht, Sitzkontakt und Fußstellung besonders aussagekräftig.

### C. Bewegung auf einem geeigneten Rig

Geprüften Clip oder bewusst gesetzte Schlüsselposen verwenden. Fußkontakte, Gewichtsverlagerung, Anlaufen, Abbremsen und Blickrichtung abstimmen. Ein Bild liefert Haltung und Komposition; ein Bewegungsclip liefert zusätzlich Rhythmus und Übergänge.

### D. Kurze Vorschau prüfen

Erst eine günstige Bewegungsvorschau rendern. Einzelbilder allein zeigen kein Zittern, abruptes Stoppen oder Rutschen zuverlässig. Technische Messungen ergänzen die visuelle Prüfung.

### E. Ausstattung, Licht und Ausgabe

Nach tragfähigem Blocking Materialien und passende Szenen-Assets ergänzen. Beleuchtung und Belichtung konsistent halten. Den finalen Render erst nach den relevanten Prüfungen starten; abgeschlossene Arbeitsschritte versioniert speichern.

Prüfkriterien:

- Figurengröße, Sitzhöhe und Abstand passen zusammen.
- Beine behalten ihre vorgesehenen Längen; Knie kippen nicht plötzlich um.
- Füße halten in den vorgesehenen Standphasen Kontakt zum Boden.
- Hände, Kleidung und Körper durchdringen keine störenden Flächen.
- Kamera zeigt Handlung und Blickbeziehung; Brennweite und Fahrt entsprechen dem Auftrag.
- Exporte enthalten den vereinbarten Framebereich, die Bildrate und gegebenenfalls keine Audiospur.
- Abhängigkeiten fehlen beim erneuten Öffnen nicht.

## 7. Skills für Koordination und Datenorganisation

Skills bündeln Anweisungen und bei Bedarf Skripte, Referenzen oder Vorlagen. Sie sollen klar abgegrenzte Aufgaben übernehmen. [OpenAI: Skills erstellen](https://developers.openai.com/codex/skills)

### 7.1 Installierte Projekt-Skills

Die ersten beiden Skills Koordinator und Asset-Organizer wurden um Setup, Asset-Suche, Figurenimport, Rig-Werkzeuge, Bewegungsprüfung, Lookdev und Renderausgabe ergänzt. Quellen stehen unter `skills/`, installierte Kopien in den jeweiligen Zielprojekten unter `.agents/skills/`. Aufgaben und Einstieg: [README.md](README.md).

### 7.2 Wiederverwendung in anderen Projekten

Der benutzerweite Einstieg `3d-pipeline-install` enthält das portable Paket. Er installiert im gewählten Zielprojekt dieselben Skills und setzt anschließend das eigene Blender-Profil und die MCP-Verbindung auf. Hostprogramme werden wiederverwendet oder nach offizieller Anleitung installiert; Accounts werden nicht zwischen Browserprofilen kopiert. Die fertige Struktur ist nicht an dieses Projekt gebunden.

### 7.3 Koordination ohne konkurrierende Änderungen

Ein Auftrag hat eine führende Shot-Datei und einen klaren aktuellen Stand. Aufgaben können beispielsweise `offen`, `in_arbeit`, `blockiert`, `fertig` sein. Ein technisches Ergebnis und eine visuelle Beurteilung werden getrennt notiert.

Ein MCP-Auftrag nach dem anderen verändert eine bestimmte laufende Blender-Szene. Parallelisierung eignet sich eher für unabhängige Recherche oder getrennte Renderdateien. Mehrere Agenten sind dafür nicht automatisch erforderlich. Skills begründen keine zusätzliche Berechtigung für Uploads, Käufe oder Änderungen außerhalb des Auftrags.

## 8. Datenstruktur und Vorlagen

Verbindliche Struktur: [Projektkonventionen](skills/3d-pipeline-setup/references/project-contract.md). Im Zielprojekt liegen wiederverwendbare Dateien unter `Assets/`, Aufträge unter `Content/<auftrag>/`, Skills unter `.agents/skills/`. Shots werden je Auftrag pro Szene geführt; Originale und Ableitungen werden getrennt im Asset-Manifest dokumentiert. `new-shot`, `render` und `verify` sind ausführbare CLI-Kommandos.

Die [Shot-Vorlage](skills/blender-shot-coordinator/assets/shot-template.md) ergänzt den maschinenlesbaren Shot-Vertrag. Das [Asset-Manifest-Muster](skills/blender-asset-organizer/assets/asset-manifest.template.json) ist für weitere Asset-Typen vorgesehen. Unbekannte Lizenz-/Rig-Angaben nicht erfinden.

## 9. Aufbauplan und nächste konkrete Tests

| Arbeitspaket | Stand / Nachweis |
|---|---|
| Portable Einrichtung und erste Skills | Umgesetzt, Konfliktschutz und erneute Installation getestet |
| Freie Add-ons konfigurieren | Acht Pakete im Basisprofil; Details und Funktionsumfang im Testbericht |
| Eigene MCP-Verbindung | Tatsächlicher stdio-Handshake und Blender-Aufruf mit Projektprofilprüfung |
| Figurenimport | Selbst heruntergeladener CH31-Gehclip, 24 fps, 33 Frames, 65 Knochen; gespeichert und wieder geöffnet |
| Rig/Control-Rig | Rigify-Mensch/Vierbeiner und ortsfeste Fuß-IK-Steuerungen geprüft; Adobe/Rokoko auf 5.2.2 blockiert |
| Sekundäre Bewegung | Wiggle-Simulation und Bake praktisch geprüft |
| Kleine Asset-Bibliothek | CC0-Kiste mit PBR-Texturen importiert/gepackt/wieder geöffnet und beleuchtet gerendert; weitere Quellen katalogisiert |
| Weitere Skills | Neun Projekt-Skills plus portabler Einstieg, auf Testabläufen aufgebaut |
| Ausgabe | Drei isolierte Basistest-Shots und Figuren-Test mit versionierter PNG/MP4-Pipeline |
| Shot-Qualität / natürlicher Start-Stopp / Sitz- und Blickkontakt | Noch keine ästhetisch abgenommene Neufassung; der Importtest allein erfüllt diese Anforderungen nicht |
| Universelles Retargeting / komplexe Tier- und Fantasieanimation | Weiterer konkreter Rig-/Clip-Test erforderlich, nicht als erledigt kennzeichnen |

Das Grundgerüst kann für neue Produktionen verwendet werden. Die offenen Qualitätsfälle sind tatsächliche Animationsarbeit; sie werden nicht durch das bloße Installieren eines weiteren Skills als gelöst erklärt.

## 10. Pflege und Nachweis

Nach einem erfolgreichen Test die genaue Kombination aus Betriebssystem, Blender-Version, MCP-Server, Add-on-Versionen und Testdatei eintragen. Nach Updates die betroffenen Abläufe erneut testen. Ein dokumentiertes Herstellermerkmal bleibt bis zu diesem Nachweis „dokumentiert“ und wird nicht als „hier funktionierend“ ausgegeben.

Quellen sind direkt an den betreffenden Abschnitten verlinkt. Die konkret eingerichtete Kombination und ihre Grenzen stehen im Testbericht; eine umfassende Qualitätsabnahme beliebiger Animationen ist nicht zugesichert.
