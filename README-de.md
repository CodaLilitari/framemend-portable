# FrameMend Portable

> **v0.1.1 — ausschließlich Kontoumzug:** Das maßgebliche Repository ist [CodaLilitari/framemend-portable](https://github.com/CodaLilitari/framemend-portable).
> Laut Maintainer sind beide GitHub-Konten eingeschränkt. Die folgenden Links benennen die vorgesehenen Release-Dateien; sie belegen weder Veröffentlichung noch öffentlichen Zugriff.
> Bestehende Pakete wechseln das Konto nicht automatisch. Entpacken Sie ein geprüftes ZIP in einen neuen Ordner und behalten Sie die alte Installation; siehe [manueller Umzug](docs/account-migration.md). Ein lokal bereitgestelltes Paket lässt sich unabhängig vom öffentlichen GitHub-Zugriff installieren; Komponentendownloads beim ersten Start benötigen weiterhin Netzwerkzugriff.
> Verarbeitungscode und Abhängigkeiten sind unverändert. Die v0.1.0-Prüfergebnisse und RC.14-Bilder bleiben historische Nachweise; neue GPU-Tests werden nicht behauptet.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

> **Änderungshinweis:** Dieses README wurde vom FrameMend-Portable-Fork aus
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> weiterentwickelt; siehe [CHANGELOG.md](CHANGELOG.md).

**Portabler Sora-Wasserzeichenentferner für Windows — ein unabhängiger Fork,
optimiert für NVIDIA-GeForce-RTX-GPUs mit CUDA-Beschleunigung und erweiterter
temporaler Bereinigung.**

> **Identität der stabilen Version v0.1.1:** Der Release-Tag lautet
> `windows-cuda-v0.1.1`. Als öffentliche Binärdateien sind ausschließlich
> `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` und die danebenliegende
> Datei `.zip.sha256` zulässig. Laden Sie diese Dateien, sobald verfügbar, nur
> von der
> [Releases-Seite](https://github.com/CodaLilitari/framemend-portable/releases).
> Dieser Text allein belegt nicht ihre aktuelle Verfügbarkeit;
> prüfen Sie den unveränderlichen Release-Eintrag und die Prüfsumme auf der
> Releases-Seite. Verwenden Sie nicht die
> automatisch erzeugten GitHub-Quellcodearchive. Umfang und Grenzen der Prüfung
> stehen in den
> [v0.1.0-Versionshinweisen](docs/release-notes/windows-cuda-v0.1.0.md);
> sie sind keine allgemeine Hardware-, Stabilitäts- oder Qualitätsgarantie.
>
> **Wichtiger Lizenzhinweis:** Das aktuelle Inventar mit 20 Komponenten führt 9
> verifizierte und 11 unverifizierte Einträge, darunter Detektor- und PCM-
> Gewichte sowie den Befund zum aktiven E2FGVI/FuseFormer-abgeleiteten
> Quellcode. Dies ist keine Rechtsberatung, und der Build wird nicht als
> vollständig rechtlich freigegeben dargestellt. Eine ausdrückliche Bestätigung
> bedeutet nur, dass Sie die Warnung gelesen haben; sie erteilt keine
> Erlaubnis, Lizenz oder zusätzlichen Rechte.
>
[English](README.md) | [Русский](README-ru.md) |
[Українська](README-uk.md) | **Deutsch** |
[Chahta Anumpa](README-cho.md) | [简体中文](README-zh.md) |
[繁體中文](README-zh-Hant.md) | [日本語](README-ja.md) |
[한국어](README-ko.md) | [Español — Latinoamérica](README-es-419.md) |
[Português — Brasil](README-pt-BR.md) | [Français](README-fr.md) |
[ไทย](README-th.md) | [Tiếng Việt](README-vi.md)

**Dokumentation:** [vollständiges Windows-Benutzerhandbuch](docs/windows-user-guide.md) ·
[visueller Windows-Schnellstart](docs/windows-quick-start.md) ·
[ausführliche portable Ein-Klick-Anleitung](one-click-portable.md) ·
[CLI-Referenz](docs/cli-reference.md) ·
[Quell-, Python- und Web-Schnittstellen](docs/developer-guide.md) ·
[v0.1.0-Versionshinweise](docs/release-notes/windows-cuda-v0.1.0.md)

> **Hinweis zum unabhängigen Fork:** FrameMend Portable ist ein unabhängiger
> Fork von
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner),
> erstellt von **linkedlist771** und unter Apache-2.0 veröffentlicht. Das
> Projekt ist weder mit linkedlist771 noch mit OpenAI oder NVIDIA verbunden
> und wird von keiner dieser Parteien unterstützt.
>
> Die portable Windows-Laufzeit, das CUDA-Profil für die RTX-50-Serie, die
> Stapelwarteschlange, vier Bereinigungs-Engines, die erweiterte temporale
> Szenen-/Spurabsicherung, die optionale NVIDIA-VFX-Bereinigung und
> -Hochskalierung, der NVENC-Pfad und die Wiederherstellung unterbrochener
> Stapel dieses Forks wurden von **Andrei Pemberton**
> ([@andreipemberton](https://github.com/andreipemberton)) gemeinsam mit
> **Coda Lilitari**, der KI-Entwicklungspartnerin des Projekts, entwickelt. GitHub-Konto: [CodaLilitari](https://github.com/CodaLilitari). Repository und
> Releases des FrameMend-Forks werden von Andrei Pemberton gepflegt und
> veröffentlicht.

FrameMend Portable erkennt das bewegliche Sora-Wasserzeichen mit einem
YOLO-Modell und rekonstruiert den erkannten Bereich. Verwenden Sie das Programm
nur für Videos, die Ihnen gehören oder die Sie bearbeiten dürfen.

Die Entwicklungsgeschichte des Forks steht in [CHANGELOG.md](CHANGELOG.md).

**Projektbeschreibung:** FrameMend Portable ist ein unabhängiger,
Windows-portabler Sora-Wasserzeichenentferner mit
Mehrdatei-Stapelverarbeitung, einzelnen Ausgabevideos, LaMa, E2FGVI-HQ,
ProPainter, experimentellem DiffuEraser, NVENC, quellenschonenden und
verlustfreien Ausgabeprofilen, CUDA-Optimierung für die RTX-50-Serie,
optionaler gleichauflösender NVIDIA-VFX-Bereinigung und Hochskalierung,
manueller Stapelwiederherstellung sowie einer Weboberfläche in vierzehn Sprachen.
Temporale Engines und NVIDIA VFX erfordern CUDA; LaMa bietet einen langsameren
CPU-Fallback. Entwickelt von Andrei Pemberton gemeinsam mit der
KI-Entwicklungspartnerin Coda Lilitari.

<table>
  <tr>
    <td width="50%">
      <h3 align="center">Wasserzeichen entfernt</h3>
      <video src="https://github.com/user-attachments/assets/8cdc075e-7d15-4d04-8fa2-53dd287e5f4c" width="100%"></video>
    </td>
    <td width="50%">
      <h3 align="center">Original</h3>
      <video src="https://github.com/user-attachments/assets/4f032fc7-97da-471b-9a54-9de2a434fa57" width="100%"></video>
    </td>
  </tr>
</table>

## Verbesserungen dieses Forks

- Selbststartender Windows-Launcher, der unabhängig vom Speicherort
  funktioniert
- Aktualisierungsfähige portable Struktur. v0.1.1 ist die aktuelle einmalige
  Grenze für eine manuelle Neuinstallation unter `C:\FM`: Die unveränderlichen
  RC.12-/RC.13-Pakete besitzen einen inkompatiblen Release-Parser und
  Archivwurzelvertrag. Schema-2-Updates nach v0.1.1 können beim Web-Start
  angeboten und erst angewendet werden, wenn unveränderliche GitHub-Metadaten, der
  exakte ZIP-Digest, das interne Inventar verwalteter Dateien und der finale
  Commit-Marker `launcher.dat` übereinstimmen
- Private CPython-3.13.15-Laufzeit und FFmpeg innerhalb des entpackten Ordners
- PyTorch 2.13.0 und TorchVision 0.28.0 mit CUDA 13.0 und nativer Unterstützung
  der RTX-50-Serie (`sm_120`)
- Abgestimmte Sicherheitsaktualisierung der Laufzeit auf pip 26.2.1, Gradio
  6.25.0, FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0 und Requests 2.34.2;
  Diffusers 0.40.0 enthält die upstream-seitige Prüfung von Pfaden in
  Shard-Indexdateien, während Transformers 5.14.1 auf dem geprüften
  Integrationsstand bleibt; FFmpeg verwendet den langfristig verfügbaren
  stabilen Build
  `n8.1.2-34-g9b6c8969e0`
- Der unten beschriebene begrenzte DiffuEraser-Test wurde unter Diffusers
  0.40.0 wiederholt: Der synthetische CUDA-Test mit 22×264×264 bestand auf einer
  RTX 5070 Ti mit exakt erhaltenen Pixeln außerhalb der Maske. Dies belegt nur
  diesen begrenzten Test in der endgültigen Laufzeit, nicht reale Videos
- Mehrfachauswahl über den Dateidialog, wiederholtes Hinzufügen weiterer
  Dateigruppen und Drag-and-drop
- Unabhängige Bedienelemente für **Wasserzeichen entfernen**, optionale
  gleichauflösende NVIDIA-Bereinigung (Entrauschen und Entschärfen) und optionale
  Hochskalierung; nur ein Stapel ohne jeden aktivierten Verarbeitungsschritt
  wird abgewiesen
- NVIDIA-Entrauschen und -Entschärfen lassen sich unabhängig oder gemeinsam
  aktivieren; gemeinsam gilt Entrauschen → Entschärfen → Hochskalierung und die
  Oberfläche warnt vor möglicher Überbearbeitung
- Unterstützte CLI und Python-Stapel-API auf demselben Dienst
  `framemend.pipeline` wie die Weboberfläche: Verarbeitung, Wiederherstellung,
  Diagnose, Modellvorbereitung, Lizenzübersicht und Abbruch
- Umschaltbare Weboberfläche auf Englisch, Russisch, Ukrainisch, Deutsch,
  modernem Choctaw, vereinfachtem und traditionellem Chinesisch, Japanisch,
  Koreanisch, lateinamerikanischem Spanisch, brasilianischem Portugiesisch,
  Französisch, Thailändisch und Vietnamesisch; Englisch ist immer die
  Standardsprache
- Vier Engines: schneller LaMa-Modus, E2FGVI-HQ, optionaler ProPainter und
  experimenteller DiffuEraser
- Unblend, eine eigene Engine für Ihre eigenen Clips: Sie berechnet das Bild unter einem
  einzigen vermessenen Zeichen zurück und lehnt jedes andere Zeichen ab
- Optionale NVIDIA-VFX-Bereinigung mit Entrauschen oder Entschärfen in
  Quellauflösung, danach bei Bedarf Video Super Resolution und nur eine
  abschließende Kodierung; native `*_clean`-Master bleiben standardmäßig
  erhalten und können nur nach geprüfter Ableitung und einer frischen starken
  Prüfung der unveränderten erzeugten Bereinigungsdatei gezielt weggelassen werden
- Harte Szenenschnitte und Sprünge der Wasserzeichenspur teilen temporale
  Fenster, damit ein Modelllauf keine verschiedenen Szenen oder Ecken mischt
- Wählbare konservative, standardmäßige und breitere Maskenabdeckung mit
  geprüftem szenenlokalem Box-Smoothing und begrenzter Lückenwiederherstellung
- Wählbare Profile für ausgewogene oder hochwertige H.264-Ausgabe sowie
  verlustfreie FFV1-Master, mit NVENC-Beschleunigung und automatischem
  Rückfall auf x264
- Exakte Ausgabe ohne Neukodierung, wenn kein Wasserzeichen erkannt wird
- Bitgenaues Kopieren kompatibler Audiospuren; hochwertiges AAC dient nur als
  Kompatibilitäts-Rückfall
- Bildrate, Farbangaben, Container-Metadaten und Kapitel der Quelle bleiben
  erhalten, soweit das bearbeitete Ausgabeformat dies zulässt
- Vollständiger Windows-Abhängigkeitssatz mit festgeschriebenen Hashes,
  SHA-256-Prüfung und atomarer Installation von Python, pip, FFmpeg und allen
  drei Modelldateien
- Anwendungsnahe Microsoft-C++-Laufzeitdateien, sodass PyTorch keine
  vorinstallierte Visual C++ Redistributable benötigt
- Lokale Caches, Modelle, temporäre Dateien, Protokolle und Ausgaben — keine
  Abhängigkeit von AppData oder dem Torch-Cache eines Entwicklers
- Wiederherstellung bei Fehlern der Audiozusammenführung, die ein erfolgreich
  bereinigtes Video bewahrt
- Atomare `batch_state.json`-Manifeste und eine manuelle, lokalisierte
  Wiederherstellung unterbrochener Stapel; Schema 3 migriert geeignete
  Schema-1- und Schema-2-Manifeste, ohne fertige Ergebnisse zu verlieren
- Sichtbare Wiederherstellungsprüfung und begrenzte Fehlerdetails; Bedienelemente
  und eine serverseitige Single-Flight-Sperre verhindern doppelte Resume-
  Anfragen, und die Weboberfläche veröffentlicht nur in diesem Versuch neu
  abgeschlossene Dateien
- Gradio ist standardmäßig nur lokal an `127.0.0.1` gebunden

## CUDA-Anforderung — bitte zuerst lesen

| Modus | Anforderung | Hinweise |
|---|---|---|
| **LaMa (schnell)** | NVIDIA CUDA empfohlen, aber nicht erforderlich | Bietet einen wesentlich langsameren CPU-Fallback |
| **E2FGVI-HQ (temporale Qualität)** | **NVIDIA-GPU mit funktionierendem CUDA-Treiber erforderlich** | Bewährte temporale Option; Modell wird bei Bedarf geladen |
| **ProPainter (hohe Qualität)** | **NVIDIA CUDA erforderlich** | Optionales, nichtkommerzielles Paket mit etwa 0,19 GiB |
| **DiffuEraser (experimentell)** | **NVIDIA CUDA erforderlich** | Weitere etwa 8,86 GiB nach ProPainter; extrem langsam; ein begrenzter synthetischer CUDA-Test mit 22×264×264 bestand auf einer RTX 5070 Ti, nicht repräsentativ für reales Video |
| **Unblend (Ihr eigenes vermessenes Zeichen)** | NVIDIA CUDA empfohlen, aber nicht erforderlich | Benötigt ein privates Zeichenprofil, das FrameMend nicht mitliefert |
| **NVIDIA Entrauschen/Entschärfen und Video Super Resolution (optional)** | **NVIDIA CUDA erforderlich** | NVIDIA VFX 0.1.0.1; nach Zustimmung zu NVIDIA-Bedingungen etwa 468 MiB Download |
| **Hochwertige Ausgabe** | Kompatible NVIDIA-GPU und kompatibler Treiber empfohlen | NVENC P7/CQ16; fällt automatisch auf x264 zurück |
| **Verlustfreier Master** | CPU-Encoder FFV1 ist enthalten | Sehr große MKV-Datei; für Archivierung und Weiterbearbeitung vorgesehen |

Der Bootstrap fixiert die Laufzeit auf **PyTorch 2.13.0+cu130** und TorchVision
0.28.0+cu130 mit `sm_120`-Unterstützung. Benutzer müssen **weder** CUDA Toolkit,
System-Python, Git noch FFmpeg installieren und `PATH` nicht ändern.
Installieren Sie DiffuErasers Upstream-`requirements.txt` nicht darüber: Es
fixiert ein älteres Torch und würde den geprüften RTX-50-Pfad beschädigen.

Die aktualisierte private Laufzeit verwendet **CPython 3.13.15** und **pip
26.2.1**. Bei einem verifizierten Neuaufbau bewahrt der Launcher einen gültigen
vorhandenen Hash-Seed des Gradio-Upload-Caches. So kann die Wiederherstellung
unterbrochener Stapel kompatible Cache-Dateien weiterhin authentifizieren,
ohne die Inhaltsprüfung der Quelldateien abzuschwächen.

## Portable Windows-Nutzung mit einem Doppelklick

### Voraussetzungen

- 64-Bit-Windows 10 22H2 oder Windows 11
- Internetzugang beim ersten Start
- Ein beschreibbarer, entpackter Ordner
- Ein aktueller NVIDIA-Treiber für E2FGVI-HQ sowie für beschleunigtes LaMa und
  NVENC

### Start

1. Prüfen Sie die stabile Version auf der Releases-Seite und laden Sie dann das kanonische schlanke Windows-CUDA-Starter-ZIP herunter
   und die zugehörige SHA-256-Datei.
   Diese Dateinamen belegen für sich allein keine Verfügbarkeit;
   bestätigen Sie vor der Verwendung den unveränderlichen Release-Eintrag und
   die Prüfsumme.
2. Entpacken Sie das vollständige ZIP so, dass die Anwendung unter **`C:\FM`** liegt.
3. Doppelklicken Sie auf **`C:\FM\run.bat`**.
4. Lassen Sie das Fenster beim ersten Start geöffnet, während die private
   Laufzeit vorbereitet wird.
5. Die Anwendung öffnet sich im Browser; wählen Sie ein einzelnes Video oder
   einen vollständigen Stapel in derselben Warteschlange.

Das ZIP behält seinen Versionsnamen, enthält aber den Ordner `FM`.
Entpacken Sie es so, dass die Anwendung unter `C:\FM` liegt, und starten
Sie sie nicht direkt aus dem ZIP. Der kurze Stamm und kurze, kollisionssichere
Staging-Namen umgehen bekannte Pfadgrenzen von Drittkomponenten, ohne die
systemweite Windows-Richtlinie für lange Pfade zu benötigen. Neue automatische
Stapelordner heißen `b_YYYYMMDD_HHMMSS_xxxxxx`; erzeugte Ausgabe- und
Uploadpfade werden in ein Budget von 220 UTF-16-Einheiten eingepasst, ohne
Quelldateien umzubenennen oder zu verändern.

Das kleine Starter-ZIP lässt die mehrere Gigabyte große Laufzeit und Gewichte
bewusst weg. Beim ersten Start werden die geprüften Artefakte für **CPython
3.13.15** und **pip 26.2.1**, die hashgesperrten Wheels **PyTorch
2.13.0+cu130** und TorchVision 0.28.0+cu130 sowie der FFmpeg-Build
`n8.1.2-34-g9b6c8969e0` geladen. Detektor und Modellpakete werden
bei Bedarf geladen, nach exakter Größe und SHA-256 geprüft und bleiben im
portablen Ordner.
NVIDIA VFX ist ebenfalls nicht im Starter-ZIP enthalten. Nach ausdrücklicher
Zustimmung zu den separaten NVIDIA-Bedingungen lädt und prüft die Anwendung das
offizielle festgeschriebene Wheel `nvidia-vfx` 0.1.0.1: etwa **468 MiB**
Download und **793 MiB** installiert unter `user_data`. Öffentlich wird nur das
schlanke Starter-ZIP veröffentlicht; NVIDIA-Wheel, DLLs, Modelle und der lokale
FullOffline-Build sind nicht darin enthalten.

Alle veränderlichen Dateien verbleiben in:

Die Verzeichnisnamen `python` und `ffmpeg` bleiben fest; die Prüfsummendatei
verwendet die Endung `.sha256` (der vollständige Releasename endet auf
`.zip.sha256`).

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

### Portable Aktualisierungen

Historisch war RC.12 das erste updaterfähige Paket; RC.11 und ältere
Installationen konnten es daher nicht selbst erkennen. Für diesen Übergang war
eine manuelle RC.12-Installation erforderlich. Das ist historischer Kontext,
nicht die aktuelle Installationsanweisung. Die Aktualisierungsabfrage steht
standardmäßig auf **Nein**: Ohne ausdrückliche Zustimmung wird kein
Aktualisierungs-ZIP heruntergeladen und keine verwaltete Anwendungsdatei
geändert. Normale CLI-Befehle zeigen diese Abfrage nie an und installieren
keine Aktualisierung stillschweigend.

> **Aktuelle einmalige saubere Installation für v0.1.1:** Die Updater von RC.12 und RC.13
> verarbeiteten GitHub-Antworten mit mehreren Releases falsch und erwarteten
> noch den alten, versionsbezogenen ZIP-Stammordner. Installieren Sie v0.1.1
> deshalb manuell neu unter `C:\FM` und behalten Sie den bisherigen
> Ordner als Rückfallkopie. Kopieren Sie nur fertige Ausgaben und gewünschte
> Einstellungen; führen Sie `python/`, `ffmpeg/`, Updater-Transaktionen, Caches
> oder ausstehende Wiederherstellungsdaten nicht zusammen.

Automatisch angewendet werden darf nur eine eindeutig bestimmte, neuere und
unveränderliche Veröffentlichung aus `CodaLilitari/framemend-portable`.
Die Prüfung über die GitHub API muss den SHA-256-Wert des exakten ZIPs
bestätigen; das interne `UPDATE_MANIFEST.json` muss Größe und SHA-256 jeder
verwalteten Datei bestätigen, und `launcher.dat` muss genau dieses Manifest
binden. Nach erfolgreicher Aktualisierung wird FrameMend erneut geöffnet. Bei
fehlender Netzwerkverbindung, Ablehnung oder einem Download- beziehungsweise
Prüffehler startet ohne Blockierung die bereits installierte Version.

Die Aktualisierung ersetzt ausschließlich verwaltete Anwendungsdateien. Die
Ordner `models/`, `python/`, `ffmpeg/` und `user_data/` einschließlich
Ausgaben, Protokollen und Wiederherstellungsdaten unterbrochener Stapel bleiben
unverändert erhalten.

Nach einer angenommenen Anwendungsaktualisierung prüft der Launcher den exakten
Vertrag der privaten Laufzeit — Schema, Versionen und den SHA-256-Wert der neuen
hashgebundenen Abhängigkeitsdatei des Releases — bevor Python oder PyTorch
importiert beziehungsweise CUDA initialisiert wird. Eine vollständig passende
Laufzeit wird weiterverwendet. Eine veraltete oder abweichende Laufzeit wird aus
der neuen Release-Sperrdatei neu aufgebaut; der letzte bestätigte Ordner
`python/` wird zuvor in den festen Rollback-Ordner `.fmold` verschoben.
FrameMend behält genau eine unmittelbar vorherige Laufzeitgeneration. Der feste
sechs Zeichen lange Name hält das geprüfte Windows-Pfadbudget deterministisch.
Wird die Einrichtung nach der Umschaltung, aber vor dem Schreiben der neuen
Laufzeitmarkierung unterbrochen, stellt der nächste Start die bestätigte
`.fmold`-Generation wieder her. Die Abhängigkeits-Pins des portablen Releases
sind maßgeblich. Benutzerdefinierte Umgebungen mit anderen
Abhängigkeitsversionen werden nur bei einer Installation aus dem Quellcode
unterstützt.

### Absturzdiagnose

Nach Bootstrap und Vorabprüfung legt jeder Start des App-Servers einen lokalen
Laufordner unter `user_data/logs/runs/<run-id>/` an. Er enthält `console.log`
(gespiegelte Konsolenausgabe), `gpu.csv` (regelmäßige GPU-Telemetrie),
`faults.log` (Python-Fehlerdiagnose) und `activity.json` (Phasenmarken für
Stapel, Modell und Video). Während des Laufs ist `status.running.json`
vorhanden; bei einem normalen Abschluss wird es durch `status.completed.json`
oder `status.failed.json` ersetzt.

Diese Dateien bleiben lokal und werden nicht hochgeladen. Laufordner bleiben
erhalten, bis Sie sie löschen; entfernen Sie nicht mehr benötigte Ordner daher
regelmäßig von Hand. Protokolle können Videodateinamen und vollständige
Dateipfade enthalten; prüfen Sie sie vor dem Teilen. Nach einem erzwungenen
Neustart, Treiber-Reset oder Systemabsturz kann `status.running.json`
zurückbleiben. Das belegt nur, dass die Anwendung keinen ordnungsgemäßen
Abschluss aufgezeichnet hat, nicht dass sie den Absturz verursacht hat.

### Starter- oder lokales vollständiges Offline-ZIP erstellen

Der Builder erstellt standardmäßig das kleine Starter-Paket:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

Für die lokale Entwicklung können Kernlaufzeit, FFmpeg und die drei Kernmodelle
vorbereitet werden:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

Der Builder erzeugt unter `dist/` ein ZIP64-Archiv, eine `.zip.sha256`-
Prüfsumme, ein `PORTABLE_BUILD.json` nach Schema 6, das exakte Inventar
verwalteter Dateien `UPDATE_MANIFEST.json` und den manifestgebundenen
Commit-Marker `launcher.dat`. Er kopiert eine ausdrückliche Positivliste der
Anwendungsdateien, anstatt die vorhandene Umgebung des Maintainers zu
verpacken. Release-Builds lehnen einen veränderten Quellbaum ab; `-AllowDirty`
erzeugt ausschließlich einen entpackten Stand `-DEVELOPMENT-LOCAL-ONLY` und
absichtlich keine ZIP-Datei, Prüfsumme, kein Update-Manifest und keine
`launcher.dat`. Dieser Stand darf nicht veröffentlicht werden.

**FullOffline ist ausschließlich ein lokales Entwicklerwerkzeug.** Release-
und CI-Skripte dürfen es nicht als öffentlichen Artefakt hochladen. Der
öffentliche Umfang von v0.1.1 ist auf das schlanke Starter-ZIP und dessen
SHA-256-Datei beschränkt, solange korrespondierender FFmpeg-Quellcode,
Laufzeit-SBOM, Rechte an Microsoft-DLLs und sämtliche Modelllizenzen nicht
geklärt sind.

## Bereinigungsmodi

### LaMa — schnell

LaMa verarbeitet erkannte Wasserzeichenausschnitte in GPU-Batches. Auf einer
RTX 5070 Ti verwendet das automatische Profil FP16-YOLO-Batches mit 16 und
sichere FP32-LaMa-Batches mit 8 Elementen. LaMa kann auf der CPU ausgeführt
werden, die Videoverarbeitung ist dann jedoch erheblich langsamer.

### E2FGVI-HQ — temporale Qualität

E2FGVI-HQ verarbeitet geordnete Frames in überlappenden Clips, um zeitlichen
Kontext zu nutzen und Flimmern zwischen Frames zu reduzieren. Das Profil für
die RTX 5070 Ti verwendet standardmäßig:

- Clips mit 24 Frames und einer Überlappung von 6 Frames
- Einen Nachbarschaftsradius von 5 Frames und höchstens 3 Referenz-Frames
- Einen stabilen Ausschnittrand von 128 Pixeln
- 4 Pixel Basiserweiterung plus das gewählte Abdeckungsprofil
- Eine Obergrenze von 1,25 Millionen Pixeln für den aufgefüllten Ausschnitt
- BF16-Inferenz mit einem kleinen FP32-Abschnitt für deformierbare Faltung

Das ursprüngliche E2FGVI-HQ-Projekt und sein Checkpoint werden unter **CC BY-NC
4.0** behandelt und dürfen ohne gesonderte Genehmigung nur nichtkommerziell
verwendet werden. Die aktive FrameMend-Anpassung enthält außerdem von
FuseFormer abgeleiteten Quellcode; die verglichene Revision veröffentlicht
keine Lizenz. Die kombinierte E2FGVI-HQ-Komponente ist daher `unverified` und
erfordert zusätzlich die Bestätigung der ungelösten Lizenzlage. Diese
Bestätigung erteilt keine Erlaubnis.

Alle temporalen Modi beenden Referenzfenster nun an harten Szenenschnitten und
Grenzen der Wasserzeichenspur. So werden keine unabhängigen Frames vermischt,
was häufig als Riss oder Geisterbild sichtbar wird.

### ProPainter — optionale hohe Qualität

Das geprüfte ProPainter-Paket mit etwa **0,19 GiB** wird bei Bedarf geladen und
ist nicht im Starter-ZIP enthalten. Vor der Installation müssen die
nichtkommerziellen Bedingungen der S-Lab License 1.0 akzeptiert werden:

```powershell
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — experimentell

DiffuEraser verfeinert ein ProPainter-Ergebnis per Diffusion. Sein Paket fügt
etwa **8,86 GiB** hinzu; zusammen mit ProPainter sind es etwa **9,05 GiB**.
Für eine 16-GB-GPU verwendet der Adapter begrenzte Ausschnitte in
Originalauflösung, PyTorch SDPA und blockweises CPU-Offloading. Dieses
Offloading macht die Verarbeitung extrem langsam.

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

**Validierungsstatus:** Manifeste, fortsetzbare Downloads,
Abhängigkeitsisolation, Clipgrenzen und Offloading-Verkabelung sind automatisch
getestet. Unter Diffusers 0.40.0 bestand eine begrenzte synthetische
CUDA-Inferenz auf einer RTX 5070 Ti mit der kleinsten unterstützten
Ausschnittgröße über 256 Pixeln: 22 Frames mit 264×264 und zweistufigem PCM.
Das Laden dauerte 24,643 Sekunden, die Inferenz 19,186 Sekunden. Pixel außerhalb
der Maske stimmten exakt überein; die maximale von PyTorch zugewiesene bzw.
reservierte Speichermenge betrug **5.716.349.440/5.989.466.112 Bytes**. Nach dem
Abbau lagen beide Zähler wieder bei 33.554.432 Bytes. Die vom Treiber gemeldete
Gesamtbelegung betrug vor dem Test 5.093 MiB und danach 4.969 MiB. Dies war nur
ein synthetischer Test mit der kleinsten zulässigen Eingabe, keine
repräsentative Qualitäts-, Laufzeit- oder Stabilitätsvalidierung mit realem
Video. DiffuEraser bleibt experimentell und extrem langsam; verwenden Sie
E2FGVI-HQ oder ProPainter für verlässliche Arbeit.

### Unblend — präzise Wiederherstellung unter Ihrem eigenen Zeichen

Unblend übermalt den markierten Bereich nicht. Es rechnet das durchscheinende Zeichen
heraus, repariert, was der Videoencoder an dessen Rändern verändert hat, und lässt alle
Pixel außerhalb des Zeichens unverändert. Es funktioniert nur für das Zeichen eines
einzigen Kontos und benötigt dessen privates, vermessenes Profil in `models/unblend`;
FrameMend liefert keines mit und lädt keines herunter. Ohne Profil führt die Web UI die
Engine nicht auf.

Unblend liest zuerst den Kontonamen im Zeichen. Clips mit dem Zeichen eines anderen
Kontos werden abgelehnt und bleiben unverändert; Clips ohne Zeichen werden ohne
Neukodierung durchgereicht. Angenommen werden Originaldateien mit 1280×704 oder 704×1280
bei 30 fps und bis etwa 15 Sekunden. Unblend lädt weder den Detektor noch ein
Modellpaket und braucht daher keine Lizenzbestätigung; die Maskenabdeckung hat keinen
Einfluss darauf.

In einer Messung mit bekanntem Originalbild (1.184 Frames) lag die Genauigkeit auf den
Pixeln des Zeichens bei 44,1 dB PSNR, gegenüber 24,8 dB bei ProPainter und 24,2 dB bei
DiffuEraser. Das Ergebnis gilt für das Zeichen eines Kontos und ist kein allgemeiner
Benchmark.

## Maskenabdeckung und temporale Stabilisierung

Die Weboberfläche bietet für jede Engine drei Profile unter
**Maskenabdeckung**:

- **Konservativ** stabilisiert bestätigte Rahmen ohne zusätzliche
  Profilerweiterung. Dadurch bleibt mehr vom Originalbild erhalten, schwache
  Wasserzeichenränder können jedoch zurückbleiben.
- **Standard** ist voreingestellt und wird empfohlen. Das Profil glättet
  Rahmen innerhalb einer Szene, schließt nur kurze bestätigte Lücken und fügt
  einen kleinen auflösungsabhängigen Rand hinzu.
- **Breiter** verwendet ein längeres Zeitfenster und eine größere Maske für
  hartnäckige Benutzernamen oder transparente Ränder, rekonstruiert dabei aber
  mehr echtes Bildmaterial.

Alle Profile verhindern, dass eine isolierte Erkennung auf eine ganze Szene
ausgedehnt wird, stoppen an Szenenschnitten oder Positionssprüngen und füllen
keine langen unbelegten Lücken. Breiter erhöht nicht die YOLO-Erkennungsrate;
es ändert die begrenzte zeitliche Ergänzung und erweitert die Masken um
beibehaltene Erkennungen.

## Optionale NVIDIA-Bereinigung und -Hochskalierung (rc.9)

RC.9 trennt NVIDIA-Entrauschen, -Entschärfen und -Hochskalierung in unabhängige
Bedienelemente.
Alles läuft direkt in der portablen PyTorch-/Gradio-Anwendung; **ComfyUI ist
nicht erforderlich**. Jeder NVIDIA-Schritt benötigt 64-Bit-Windows, die
gebündelte CPython-3.13.15-Laufzeit, eine NVIDIA-GeForce-RTX-GPU mit funktionierender
CUDA-Unterstützung und einen kompatiblen aktuellen NVIDIA-Treiber. Studio- und
Game-Ready-Treiber können funktionieren; für lange Kreativaufgaben wird
konservativ der Studio-Treiber empfohlen.

- **Entrauschen:** standardmäßig Aus; aktiviert mit eigener Stärke, standardmäßig
  Niedrig, außerdem Mittel, Hoch und Ultra.
- **Entschärfen:** unabhängig und standardmäßig Aus; mit eigener Stärke
  Niedrig, Mittel, Hoch oder Ultra.
- Beide Effekte können gemeinsam aktiviert werden. Die Oberfläche warnt dann
  vor möglichem Texturverlust, Halos und Überbearbeitung.
- **Hochskalierung:** standardmäßig Aus.
- **Ziel:** standardmäßig UHD; außerdem FHD, QHD, UHD sowie 1,5x/2x/3x/4x,
  stets unter Beibehaltung des Seitenverhältnisses. Die Quelle wird nie
  verzerrt oder verkleinert, nur um ein Ziel zu erfüllen.
- **Hochskalierungsmodell:** standardmäßig **Standard Hoch**; außerdem
  Standard Ultra, Saubere Quelle Hoch und Saubere Quelle Ultra. Standardmodi
  eignen sich für üblich komprimierte Videos; die Modi für saubere Quellen
  sind für bereits sauberes Material mit hoher Bitrate gedacht.
- **Codec:** standardmäßig Automatisch. Bis einschließlich 4096 Pixel je
  Ausgabeseite wird H.264 gewählt; liegt eine Seite darüber, wird HEVC gewählt.
  Explizites H.264 oberhalb 4096 wird abgewiesen, ebenso jede Seite über 8192.

Sobald Bereinigung oder Hochskalierung gewählt ist, erscheint die Zustimmung
zu den NVIDIA-Bedingungen. Vor dem ersten Download müssen die
[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)
und [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)
ausdrücklich akzeptiert werden. Danach lädt und prüft die Anwendung das
offizielle [`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/) nur
unter `user_data`: Etwa 468 MiB Download belegen installiert rund 793 MiB.
Das schlanke öffentliche ZIP verteilt NVIDIA-Wheel, DLLs oder Modelle nicht.

| Verarbeitung | Ausgabe |
| --- | --- |
| Nur Wasserzeichenentfernung | `*_clean` |
| Direktes Entrauschen / Entschärfen | `*_dn` / `*_db` |
| Beide direkten Bereinigungen | `*_dn_db` |
| Direkte Hochskalierung | `*_up` |
| Direkte Bereinigung + Hochskalierung | `*_dn_up` / `*_db_up` |
| Beide direkten Bereinigungen + Hochskalierung | `*_dn_db_up` |
| Wasserzeichen + Bereinigung | `*_clean_dn` / `*_clean_db` |
| Wasserzeichen + beide Bereinigungen | `*_clean_dn_db` |
| Wasserzeichen + Hochskalierung | `*_clean_up` |
| Wasserzeichen + eine Bereinigung + Hochskalierung | `*_clean_dn_up` / `*_clean_db_up` |
| Alle vier Schritte | `*_clean_dn_db_up` |

Die kurzen Suffix-Kennungen lauten `_clean` (Wasserzeichenentfernung), `_dn`
(Entrauschen), `_db` (Entschärfen) und `_up` (Hochskalierung), immer in
Verarbeitungsreihenfolge. Bestehende Wiederherstellungsmanifeste behalten ihre
bereits aufgezeichneten älteren Dateinamen.

Bei Wasserzeichenentfernung werden zuerst alle Videos nacheinander bereinigt.
Standardmäßig werden ihre nativen `*_clean`-Master sofort veröffentlicht.
Deaktivieren Sie **Master ohne Wasserzeichen behalten**, um diese erzeugte Datei
erst nach erfolgreicher Prüfung der NVIDIA-Ableitung und einer frischen starken
Prüfung wegzulassen, die den unveränderten erzeugten `_clean`-Master bestätigt.
Eine vom Benutzer ersetzte oder bearbeitete Datei wird nicht gelöscht. Danach werden
Detektor und Bereiniger vollständig entladen und ein isolierter NVIDIA-Worker
gestartet. Pro Frame gilt strikt:

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

Die Reihenfolge **Entrauschen → Entschärfen → Hochskalierung** ist eine
FrameMend-Entwicklungsentscheidung: NVIDIA beschreibt beide Bereinigungen als
gleichauflösend und Entschärfen als nützlich vor Super Resolution, schreibt
aber keine genaue Reihenfolge der beiden Bereinigungen vor. Entschärfen kann
Rauschartefakte verstärken; prüfen Sie Ausgaben mit beiden Effekten besonders
sorgfältig.

Folgt auf die NVIDIA-Bereinigung eine Hochskalierung, wird deshalb keine
Bereinigungs-Zwischendatei gespeichert. Der native `*_clean`-Master bleibt
standardmäßig erhalten. Ist die Option deaktiviert, wird nur diese erzeugte
Datei nach erfolgreicher Prüfung der Ableitung **und** einer frischen starken
Prüfung entfernt, die bestätigt, dass der erzeugte `*_clean`-Master unverändert
ist. Hat der Benutzer die Datei ersetzt oder bearbeitet, löscht FrameMend sie
nicht. Bei Fehler, Abbruch oder fataler NVIDIA-Einrichtung wird die geprüfte
saubere Ausgabe sichtbar als beibehaltener Rückfall gemeldet und bleibt
wiederherstellbar. Ein reiner
Wasserzeichenlauf behält immer sein einziges Ergebnis. Ohne
Wasserzeichenentfernung erhält der Worker direkt die unveränderte Quelle. Nur
wenn alle drei Verarbeitungsarten ausgeschaltet sind, wird der Stapel
abgewiesen.

NVENC wird nach erfolgreicher Vorprüfung für den passenden H.264- oder
HEVC-Encoder verwendet; HEVC-MP4 erhält die `hvc1`-Kennzeichnung. Bei
fehlgeschlagener NVENC-Prüfung melden Konsole und Protokoll sichtbar den
passenden x264- oder x265-Rückfall. NVIDIA-Ableitungen bleiben auch in MKV
**verlustbehaftet**. Kompatible Audio-, Metadaten-, Kapitel- und Nebenstreams
werden soweit möglich übernommen.

Video Super Resolution kann plausible Details ergänzen, aber keine fehlenden
Informationen zurückholen. Die API wird pro Frame aufgerufen und wird hier
nicht als temporal beworben. Bewahren Sie Original und gegebenenfalls den
nativen `*_clean`-Master auf und prüfen Sie Gesichter, Text, dünne Linien,
schnelle Bewegungen, Glättung und Ringing.

Zunächst wird nur 8-Bit-SDR mit konstanter Bildrate, ohne Rotation und mit
quadratischen Pixeln unterstützt. HDR/10-Bit-, VFR-, rotierte und
anamorphotische Quellen werden übersprungen statt still verändert. Für
akzeptierte Quellen verwendet die RGB-Pipe explizit den quellbezogenen
Farbbereich und die Konvertierungsmatrix statt impliziter FFmpeg-Standardwerte.
Die zugrunde liegenden Einschränkungen stehen in NVIDIAs
[Python API](https://docs.nvidia.com/maxine/vfx-python/latest/api.html) und der
[Video-Super-Resolution-Dokumentation](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html).

Die frühere Zwei-Effekt-Kombination aus Bereinigung und Hochskalierung hat die begrenzte
rc.8-Hardwareprüfung am 03.08.2026 bestanden. Drei aufeinanderfolgende Läufe
auf der RTX 5070 Ti endeten ohne OOM oder Treiberreset; nach dem Laden beider
Effekte waren laut Treiber noch 14,62 GiB VRAM frei. Denoise Low glättete eine
hochfrequente Schachbrett-Testtextur sichtbar. Daher bleibt Bereinigung
standardmäßig ausgeschaltet, und die Ausgaben sollten geprüft werden. Die neue
Drei-Effekt-Kette von rc.9 bestand außerdem eine separate
[begrenzte RTX-5070-Ti-Prüfung](docs/validation/rc9-rtx-5070-ti.md):
drei aufeinanderfolgende vollständige Läufe, reine Bereinigung, HEVC oberhalb
von 4096, Abbruch und Wiederaufnahme, Audiosynchronität, Worker-Ende und
VRAM-Rückgabe wurden ohne OOM oder Treiberreset abgeschlossen. Auf
synthetischem Material zeigte die vollständige Kette sichtbare Kantenglättung
und leichte Halos/Ringing; die Kombination bleibt daher eine erweiterte,
quellenabhängige Option.

## Ausgabequalität und Quellenerhaltung

Die Weboberfläche verwendet standardmäßig **Hohe Qualität — empfohlen**. Auf
CUDA-Systemen nutzt dieses Profil NVENC P7, CQ16 und eine
Vollauflösungs-Mehrfachanalyse ohne eine von der Quellbitrate abgeleitete
Obergrenze. Es bleibt H.264 und ist daher weiterhin verlustbehaftet; das Video
wird beim Bereinigungs-Encode jedoch weder skaliert noch hochskaliert. Die
optionale NVIDIA-VFX-Verarbeitung verwendet eine separate, einmalige
H.264-/HEVC-Endkodierung. Das ausgewogene Profil behält das kleinere und
schnellere Verhalten mit P6/CQ18 bei.

**Verlustfreier Master** speichert die bereinigten BGR-Frames als FFV1 Level 3
in einem MKV-Container. Dadurch entsteht keine weitere verlustbehaftete
Videogeneration. Die Dateien sind jedoch sehr groß und werden von Windows und
Browsern nur eingeschränkt direkt wiedergegeben; empfohlen werden VLC, mpv,
FFmpeg oder ein FFV1-fähiges Schnittprogramm.

Wenn der Detektor in keinem dekodierten Frame ein Wasserzeichen findet, wird
die Quelle bei den normalen Profilen bitgenau unter ihrem `_clean`-Namen
kopiert, statt erneut dekodiert und kodiert zu werden. Beim verlustfreien
MKV-Profil werden die vorhandenen Streams ohne Neukodierung umgepackt. Bei
bearbeiteten Videos werden kompatible Quell-Audiospuren ohne Neukodierung
kopiert; eine AAC-Konvertierung erfolgt nur, wenn der Ausgabecontainer den
ursprünglichen Audiocodec nicht aufnehmen kann.

## Video-Stapelverarbeitung

Klicken Sie auf **Videos durchsuchen und hinzufügen**, um den Windows-Dateidialog für die
Mehrfachauswahl zu öffnen. Halten Sie Strg oder Umschalt gedrückt, um mehrere
Dateien auszuwählen, klicken Sie erneut auf die Schaltfläche, um eine weitere
Auswahl hinzuzufügen, oder ziehen Sie mehrere MP4-, MOV-, AVI- oder MKV-Dateien
in die Liste. Lassen Sie **Wasserzeichen entfernen** zum Bereinigen aktiviert
oder schalten Sie es für direkte NVIDIA-Bereinigung, Hochskalierung oder beide
aus. Klicken Sie anschließend einmal auf **Ausgewählte Videos verarbeiten**.

Der dauerhafte Ordner wird in der Weboberfläche angezeigt. Portable Stapel
liegen unter:

```text
<portable-folder>\user_data\gradio_outputs\
b_YYYYMMDD_HHMMSS_xxxxxx\
```

Eine aus dem Quellcode gestartete Weboberfläche verwendet standardmäßig
`<repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\` oder denselben
Pfad unter `FRAMEMEND_DATA_DIR`. Die unterstützte CLI speichert standardmäßig
unter `user_data\cli_outputs\b_<timestamp>_<id>\`; `--output-dir` legt
den Stapelordner fest und `--output` genau eine Datei für genau eine Eingabe.
Automatisch erzeugte Ausgabe- und Uploadpfade werden vor dem Start an ein
konservatives Windows-Budget von 220 UTF-16-Einheiten angepasst; Quelldateien
werden dabei weder umbenannt noch verändert.

Bei eingeschalteter Entfernung werden die Videos nacheinander verarbeitet, um
die GPU-Speichernutzung stabil zu halten; Detektor und gewähltes
Bereinigungsmodell bleiben dabei nur für die Bereinigungsphase geladen. Im
direkten NVIDIA-Modus wird keines von beiden geladen: Die Originaleingaben
gehen an einen isolierten NVIDIA-Worker, der die gewählten Effekte einmal für
den Stapel lädt und danach beendet wird. Sobald ein Video fertig ist, erscheint
es in der Liste abgeschlossener Dateien und verbleibt im angezeigten
Ausgabeordner. Normale Bereinigungsausgaben behalten die Container-Endung der
Quelle, beispielsweise `name_clean.mp4` oder `name_clean.mov`; verlustfreie
Master verwenden `name_clean.mkv`. Numerische Zusätze werden nur bei
Namenskollisionen angefügt. Die Weboberfläche wartet nicht mehr auf ein
gemeinsames Ergebnis-ZIP und erstellt auch keines.

Sind Entfernung und ein NVIDIA-Schritt aktiviert, entstehen zuerst die nativen
Bereinigungsausgaben. Danach wird die Bereinigungs-Engine entladen und alle
erfolgreichen Dateien durchlaufen eine gemeinsame NVIDIA-Phase. Die Master bleiben
standardmäßig erhalten; nach Deaktivierung bleiben nur geprüfte NVIDIA-Ableitungen,
wenn eine frische starke Prüfung zusätzlich den unveränderten erzeugten `_clean`-Master
bestätigt. Der genaue
Suffix folgt der Tabelle oben. Bei NVIDIA-Bereinigung plus Hochskalierung wird
nur die Endableitung kodiert.

Ist die Entfernung ausgeschaltet, erhalten die gewählten NVIDIA-Schritte die
Originaleingaben direkt. Eine Zwischenkopie `name_clean.*` wird nicht erzeugt
und jedes Original bleibt unverändert.

**Aktuellen Stapel stoppen** sendet die Abbruchanforderung außerhalb der
GPU-Warteschlange. Während der NVIDIA-Verarbeitung beendet die Aufsicht den
Worker-Prozessbaum sicher; fertige Ausgaben, native Master und Originale
bleiben erhalten. Läuft gerade eine Bereinigung oder ein geprüfter Download,
endet sie kooperativ am nächsten sicheren Punkt.

### Wiederherstellung unterbrochener Stapel

Die gemeinsame Pipeline von Weboberfläche und CLI schreibt
`batch_state.json` mit Schema 3 atomar nach der Einrichtung und
nach jedem geprüften Element oder Schritt. Gespeichert werden exakte
Einstellungen, Quellfingerabdrücke, geplante Ausgaben, Prüfungen, Fehler,
Abbruch und ausstehende Arbeit. Beim nächsten Start erscheint **Unterbrochenen
Stapel wiederherstellen** nur, wenn ein wiederherstellbares Manifest vorliegt.

Bei Standardläufen und in der Weboberfläche besitzt jeder Stapel einen
eindeutigen Ordner; dort liegt `batch_state.json` direkt neben den Ausgaben.
Verwendet die CLI dagegen ein wiederverwendetes `--output-dir` oder `--output`,
wird das Manifest isoliert unter `.fm-b\<batch-id>.json` im Ausgabeordner
gespeichert,
damit ein späterer Lauf keine früheren Wiederherstellungsdaten überschreibt.
Mit `framemend recover --root <output-folder>` werden diese Manifeste
aufgelistet. Ältere `processed_*\batch_state.json`- und
`.framemend-batches\<batch-id>\batch_state.json`-Datensätze bleiben an ihrem
Ort lesbar; ihre geprüften Ausgaben werden nicht umbenannt.

Die Fortsetzung erfolgt immer manuell: **Fortsetzen** stellt die exakten
Einstellungen wieder her, prüft vorhandene Ausgaben erneut und wiederholt nur
ausstehende oder unterbrochene Arbeit. Neue Manifeste speichern den SHA-256-
Digest der Quelle. Eine reine Zeitstempeländerung wird nur nach Inhaltsprüfung
akzeptiert; die Kompatibilität mit älteren Webstapeln ist strikt auf einen
prüfbaren Gradio-Upload-Cache begrenzt. Änderungen an Pfad, Größe oder Inhalt
werden weiterhin abgelehnt. Während einer Wiederherstellung sind die
Steuerelemente deaktiviert, ein doppelter Fortsetzen-Aufruf wird blockiert und
die Weboberfläche veröffentlicht nur Ergebnisse des aktuellen Versuchs.
**Verwerfen** markiert den Stapel als aufgegeben, ohne Quellen, Ausgaben,
Protokolle oder Manifest zu löschen. Geeignete Schema-1- und Schema-2-
Manifeste bleiben lesbar und werden beim nächsten Schreiben atomar auf Schema
3 aktualisiert, ohne fertige Ausgaben zu verlieren. Verwenden Sie in der CLI
`framemend recover`.

## Unterstützte Befehlszeile und Python-Pipeline

Portable Benutzer starten **`framemend-cli.bat`**. Benutzer einer Quell- oder
Paketinstallation starten `framemend` oder `python -m framemend`. Unterstützt
werden:

- `framemend process`
- `framemend recover`
- `framemend doctor`
- `framemend models status|install`
- `framemend licenses [--json]`
- `framemend web [--open-browser]`

`process` nimmt mehrere Dateien oder Verzeichnisse entgegen und durchsucht
Verzeichnisse ohne `--recursive` nicht rekursiv. Unterstützt werden
Wasserzeichenentfernung, eine oder beide Bereinigungen, Hochskalierung und jede
zulässige Kette. Die CLI akzeptiert Komponentenbedingungen niemals
stillschweigend. Optionen, Ausgaberegeln, Beispiele, Wiederherstellung und
Exitcodes beschreibt die [vollständige CLI-Referenz](docs/cli-reference.md).

Weboberfläche, CLI und unterstützte Python-Stapel-API sind Adapter über
`framemend.pipeline`. RC.9 ist ein sauberer Namensraumbruch: Es gibt keinen
`sorawm`-Import-Shim, keinen `SoraWM`-Alias und keinen Rückfall auf
`SORAWM_*`-Umgebungsvariablen. Wiederherstellbare Stapeldaten werden zum
Datenerhalt migriert, nicht zur API-Kompatibilität. Siehe
[Entwicklerhandbuch](docs/developer-guide.md).

## Sprachen der Weboberfläche

Die Auswahl am oberen Rand der lokalen Seite bietet:

- Englisch / English (`en`, Standard)
- Russisch / Русский (`ru`)
- Ukrainisch / Українська (`uk`)
- Deutsch (`de`)
- Modernes Choctaw / Chahta Anumpa (`cho`)
- Vereinfachtes Chinesisch / 简体中文 (`zh-Hans`)
- Traditionelles Chinesisch / 繁體中文 (`zh-Hant`)
- Japanisch / 日本語 (`ja-JP`)
- Koreanisch / 한국어 (`ko-KR`)
- Lateinamerikanisches Spanisch / Español — Latinoamérica (`es-419`)
- Brasilianisches Portugiesisch / Português — Brasil (`pt-BR`)
- Französisch / Français (`fr-FR`)
- Thailändisch / ไทย (`th-TH`)
- Vietnamesisch / Tiếng Việt (`vi-VN`)

Dies sind die vierzehn auswählbaren Lokalisierungen der Anwendung. Englisch
bleibt die Standardsprache; vereinfachtes und traditionelles Chinesisch werden
getrennt ausgewählt und nicht aus Browser oder Betriebssystem abgeleitet.

OpenAIs [Sora-2-Startseite](https://openai.com/index/sora-2/) beschreibt den
anfänglichen Start in den USA und Kanada, veröffentlicht aber keine
länderspezifischen Beliebtheitszahlen. Ein
[unabhängiger Bericht über den historischen Android-Start](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
nennt die USA, Kanada, Japan, Südkorea, Taiwan, Thailand und Vietnam. Dies ist
keine Aussage zur heutigen Verfügbarkeit des Dienstes. Die sieben zusätzlichen
Zielgruppensprachen wurden gewählt, weil OpenAI Sora-2-Informationen auf
[Japanisch](https://openai.com/ja-JP/index/sora-2/),
[Koreanisch](https://openai.com/ko-KR/index/sora-2/),
[lateinamerikanischem Spanisch](https://openai.com/es-419/index/sora-2/),
[brasilianischem Portugiesisch](https://openai.com/pt-BR/index/sora-2/),
[Französisch](https://openai.com/fr-FR/index/sora-2/),
[Thailändisch](https://openai.com/th-TH/index/sora-2/) und
[Vietnamesisch](https://openai.com/vi-VN/index/sora-2/) veröffentlicht hat.
Diese Lokalisierungen belegen weder Beliebtheit, Verfügbarkeit, Unterstützung
noch einen länderspezifischen Start.
Diese Sprachauswahl dient der Abdeckung der Startmärkte und einer breiteren
Zielgruppe; sie ist keine verifizierte Beliebtheitsrangliste.
Auf diesen lokalisierten OpenAI-Seiten steht inzwischen, dass das ursprüngliche
Sora-Erlebnis am 26. April 2026 eingestellt wurde; sie belegen daher keine
aktuelle Produktverfügbarkeit.

Die Choctaw-Lokalisierung verwendet die zeitgenössische Orthografie der Choctaw
Nation, wo eine dokumentierte Entsprechung verfügbar ist. Verständliche
englische Fachbegriffe bleiben erhalten, wenn kein standardisierter
Softwarebegriff bestätigt werden konnte. Eine Prüfung durch
Muttersprachlerinnen, Muttersprachler und die Gemeinschaft ist willkommen.

## Installation aus dem Quellcode

Für Windows-Benutzer wird der oben beschriebene portable Launcher empfohlen.
Entwickler können stattdessen mit [uv](https://docs.astral.sh/uv/) aus dem
Quellcode installieren:

```bash
uv sync
```

Die reproduzierbare Ausgangsbasis für die Installation aus dem Quellcode ist
CPython 3.13.15. Auf unterstützten 64-Bit-Systemen mit Windows oder Linux wählt
dieses Projekt PyTorch 2.13.0 mit CUDA 13.0. Für eine manuell eingerichtete
Umgebung muss FFmpeg installiert oder in `ffmpeg/` abgelegt sein.

Unterstützten Web-Befehl starten, ohne den Browser automatisch zu öffnen:

```bash
python -m framemend web
```

Fügen Sie `--open-browser` nur hinzu, wenn der Browser automatisch geöffnet
werden soll. `run.bat` bleibt der browserorientierte portable Start.

Unterstützte Python-Stapelverwendung:

```python
from pathlib import Path

from framemend import BatchRequest, BatchSettings, process_batch

result = process_batch(
    BatchRequest(
        inputs=(Path("input.mp4"),),
        output_dir=Path("outputs"),
        settings=BatchSettings(
            watermark=True,
            cleaner="lama",
            preserve_clean_master=True,
            accept_unresolved_licenses=True,
        ),
    )
)

for output in result.outputs:
    print(output)
```

## Erweiterte Einstellungen

Die portablen Standardwerte eignen sich für eine RTX 5070 Ti. Folgende
optionale Umgebungsvariablen stehen zur Verfügung:

- `FRAMEMEND_DETECTION_BATCH_SIZE`
- `FRAMEMEND_INPAINT_BATCH_SIZE`
- `FRAMEMEND_UNBLEND_BATCH_SIZE`
- `FRAMEMEND_USE_NVENC=0`, um Software-x264 zu erzwingen
- `FRAMEMEND_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `FRAMEMEND_MASK_COVERAGE=conservative|standard|wider`
- `FRAMEMEND_NVENC_PRESET`, `FRAMEMEND_NVENC_CQ` und `FRAMEMEND_NVENC_MULTIPASS`
- `FRAMEMEND_GRADIO_PORT`, um einen festen lokalen Port anzufordern
- `FRAMEMEND_E2FGVI_CLIP_LENGTH`
- `FRAMEMEND_E2FGVI_OVERLAP`
- `FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE`
- `FRAMEMEND_E2FGVI_MAX_REFS`
- `FRAMEMEND_E2FGVI_ROI_MARGIN`
- `FRAMEMEND_E2FGVI_MASK_PADDING`
- `FRAMEMEND_E2FGVI_MAX_ROI_PIXELS`
- `FRAMEMEND_E2FGVI_BF16`
- `FRAMEMEND_E2FGVI_COMPILE`

## Datensatz

Der ursprüngliche Autor hat den beschrifteten Detektor-Datensatz auf
[Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset)
veröffentlicht.

## Lizenz und Hinweise

> **Technischer Compliance-Audit, keine Rechtsberatung.** Ungelöste Einträge
> bleiben ungelöst; FrameMend Portable v0.1.1 wird nicht als vollständig
> rechtlich freigegeben dargestellt. Zustimmung zu Bedingungen oder
> Bestätigung einer Warnung erteilt keine Erlaubnis und ersetzt keine Prüfung
> der Rechte für die beabsichtigte Nutzung und Weitergabe.

FrameMend Portable bleibt ein Apache-2.0-Fork von SoraWatermarkCleaner von
linkedlist771. Die Stammdatei [LICENSE](LICENSE) bleibt unverändert erhalten.
Das Projekt ist unabhängig und weder mit linkedlist771, OpenAI oder NVIDIA
verbunden noch von ihnen unterstützt.
Optionale und Laufzeitkomponenten behalten ihre eigenen Lizenzen. Insbesondere:

- Ultralytics bleibt vorläufig ein AGPL-3.0-Paket; vollständiger AGPL-Text und
  Quelladresse sind enthalten, die Rechte an den verwendeten
  Detektorgewichten bleiben jedoch ungelöst.
- Das ursprüngliche E2FGVI-HQ-Projekt/Checkpoint und ProPainter unterliegen
  nichtkommerziellen Bedingungen. Die aktive E2FGVI-Anpassung enthält jedoch
  FuseFormer-abgeleiteten Code ohne Lizenz in der verglichenen Revision; auch
  die geänderte vendorte Zuordnung von ProPainter/RAFT und DiffuEraser ist nicht
  vollständig belegt. Diese Einträge bleiben `unverified`. Stable-Diffusion-
  Komponenten behalten eigene OpenRAIL-Bedingungen; NVIDIA VFX separate
  NVIDIA-Bedingungen.
- Herkunft und Rechte von Code und Gewichten für LaMa/Big-LaMa und
  SpyNet/OpenMMLab werden getrennt erfasst; eine Codelizenz darf nicht
  automatisch auf Gewichte übertragen werden.
  Sind Gewichtsrechte nicht unabhängig belegt, bleibt der Eintrag
  `unverified`/ungelöst.
- Das festgeschriebene Repository der PCM-Gewichte nennt keine Lizenz. Ihr
  Status ist daher ungelöst und nicht Apache-2.0.
- Der portable FFmpeg-Build steht unter GPL. FullOffline bleibt ein lokales
  Entwicklerwerkzeug und ist kein veröffentlichter Artefakt.

Prüfen Sie vor Nutzung, Weitergabe oder kommerziellem Einsatz die
Quelllizenzgrenze in [LICENSE_SCOPE.md](LICENSE_SCOPE.md), die vollständigen
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), das maschinenlesbare
[THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json) und den datierten
[technischen v0.1.0-Lizenzaudit](docs/license-audit/windows-cuda-v0.1.0.md).
Das Manifest nennt Version, Quellrevision, Hashes, Lizenzdateien,
Weitergabestatus, nötige Zustimmungen und den Status `verified`/`unverified`.

## Zitat

Bitte bewahren Sie das Zitat des ursprünglichen Projekts:

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## Danksagungen

- **linkedlist771** für das ursprüngliche SoraWatermarkCleaner-Projekt und den
  Detektor
- **Andrei Pemberton**
  ([@andreipemberton](https://github.com/andreipemberton)) und **Coda Lilitari**
  (KI-Entwicklungspartnerin) für
  die portable Windows-Laufzeit, die CUDA-/RTX-50-Optimierung,
  die Streaming-Stapelwarteschlange, die vierzehnsprachige Weboberfläche, die
  Integration von vier Engines, Szenen-/Spurgrenzen, geprüfte Bedarfspakete,
  die sequenzielle NVIDIA-VFX-Bereinigung/Hochskalierung, die
  Stapelwiederherstellung, den NVENC-Pfad und Zuverlässigkeitsverbesserungen
- [IOPaint](https://github.com/Sanster/IOPaint) für die LaMa-Integration, auf
  der der fokussierte Laufzeitpfad basiert
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) für die Architektur zur temporalen
  Video-Rekonstruktion
- [ProPainter](https://github.com/sczhou/ProPainter) und
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser) für ihre optionalen
  Video-Rekonstruktionsarchitekturen
- [NVIDIA Video Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
  für die optionale, separat lizenzierte Video-Super-Resolution-Laufzeit.
  Dieses Projekt ist nicht mit NVIDIA verbunden oder von NVIDIA unterstützt.
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) für die
  Objekterkennung
