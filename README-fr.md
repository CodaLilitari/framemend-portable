# FrameMend Portable

> **v0.1.1 — migration de compte uniquement :** le dépôt de référence est [CodaLilitari](https://github.com/CodaLilitari)/[framemend-portable](https://github.com/CodaLilitari/framemend-portable).
> Le responsable du projet signale des restrictions sur les deux comptes GitHub. Les liens ci-dessous désignent les fichiers prévus ; ils ne prouvent ni leur publication ni leur accès public.
> Les anciens paquets ne changent pas automatiquement de compte. Extrayez un ZIP vérifié dans un nouveau dossier et conservez l'ancienne installation ; voir la [migration manuelle](docs/account-migration.md). Un paquet fourni localement peut être installé sans accès public à GitHub, mais les téléchargements de composants au premier lancement nécessitent toujours le réseau.
> Le code de traitement et les dépendances sont inchangés. Les résultats de v0.1.0 et les captures de RC.14 restent historiques ; aucun nouveau test GPU n'est revendiqué.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

> **Avis de modification :** Ce README a été modifié à partir de
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> dans le fork FrameMend Portable ; voir [CHANGELOG.md](CHANGELOG.md).

**Outil de suppression du filigrane Sora pour Windows — un fork portable indépendant,
optimisé pour les GPU NVIDIA GeForce RTX avec accélération CUDA et nettoyage temporel étendu.**

> **Identité de la version stable v0.1.1 :** l'étiquette de publication est
> `windows-cuda-v0.1.1`, avec `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` et son
> fichier `.zip.sha256` adjacent comme seul actif binaire public admissible.
> Lorsqu'ils sont disponibles, téléchargez ces fichiers portant exactement ces noms depuis la
> [page Releases](https://github.com/CodaLilitari/framemend-portable/releases) ; n'utilisez pas les
> archives de code source générées automatiquement par GitHub comme application portable.
> Ce document n'établit pas à lui seul qu'un fichier est actuellement disponible ; vérifiez
> l'enregistrement immuable de la version et sa somme de contrôle sur la page Releases.
> Les éléments de preuve limités de v0.1.0 sont consignés dans les [notes de
> version](docs/release-notes/windows-cuda-v0.1.0.md) ; ils n'établissent pas de
> garanties universelles en matière de matériel, de stabilité, de compatibilité ou de qualité
> visuelle.
> **Avertissement technique sur les licences :** L'inventaire des 20 composants de v0.1.0 recense
> 9 entrées vérifiées et 11 entrées non vérifiées, y compris les poids des détecteurs, les
> poids PCM et le constat actif relatif au code dérivé d'E2FGVI/FuseFormer. Il ne s'agit pas
> d'un avis juridique et cette compilation n'est pas présentée comme entièrement validée sur
> le plan des licences. Confirmer un avertissement indique seulement qu'il a été examiné ;
> cela ne crée aucune autorisation, ne résout aucun problème de licence et n'accorde aucun
> droit supplémentaire.
>
[English](README.md) | [Русский](README-ru.md) | [Українська](README-uk.md) |
[Deutsch](README-de.md) | [Chahta Anumpa](README-cho.md) |
[简体中文](README-zh.md) | [繁體中文](README-zh-Hant.md) |
[日本語](README-ja.md) | [한국어](README-ko.md) |
[Español — Latinoamérica](README-es-419.md) |
[Português — Brasil](README-pt-BR.md) | **Français** |
[ไทย](README-th.md) | [Tiếng Việt](README-vi.md)

**Documentation:** [Guide d'utilisation complet de Windows](docs/windows-user-guide.md) ·
[Démarrage rapide visuel de Windows](docs/windows-quick-start.md) · [Guide d'utilisation
détaillé d'un clic](one-click-portable.md) · [Référence CLI](docs/cli-reference.md) ·
[Interfaces source, Python et Web](docs/developer-guide.md) · [Notes de version du
v0.1.0](docs/release-notes/windows-cuda-v0.1.0.md)

> **Avis de fork indépendant :** FrameMend Portable est un fork indépendant de
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner), créé par
> **linkedlist771** et distribué sous licence Apache-2.0.
> Il n'est ni affilié à linkedlist771, OpenAI ou NVIDIA, ni approuvé par ces entités.
> La portabilité Windows de ce fork, le profil CUDA de la série RTX 50, la file d'attente par
> lots, le parcours à quatre moteurs de nettoyage, le nettoyage temporel avancé sécurisé par
> scène et trajectoire, le
> nettoyage NVIDIA VFX facultatif et le traitement Video Super Resolution, la voie NVENC, la
> récupération par lots interrompus et le durcissement de la conservation des sources ont été
> développés par **Andrei Pemberton** ([@andreipemberton](https://github.com/andreipemberton))
> en collaboration avec **Coda Lilitari**, collaboratrice de programmation IA.
> Le dépôt et les versions du fork FrameMend sont maintenus et publiés par Andrei
> Pemberton.

FrameMend Portable détecte le filigrane Sora mobile avec un modèle YOLO et reconstruit la
région détectée. Utilisez-le uniquement sur les vidéos que vous possédez ou êtes autorisé à
modifier.

L'historique du développement du fork est consigné dans [CHANGELOG.md](CHANGELOG.md).

**Description du projet :** FrameMend Portable est un outil indépendant et portable sous
Windows pour supprimer le filigrane Sora, avec traitement par lots de plusieurs fichiers, sorties propres
individuelles, LaMa, E2FGVI-HQ, ProPainter, DiffuEraser expérimental, profils de sortie
NVENC fidèles à la source et maîtres sans perte, nettoyage NVIDIA VFX facultatif à résolution
identique et mise à l'échelle facultative, réglages CUDA pour la série RTX 50, nettoyage temporel étendu, récupération
manuelle des lots interrompus et quatorze langues sélectionnables dans l'interface Web.
CUDA est nécessaire pour tous les moteurs temporels et le traitement NVIDIA VFX ; LaMa
dispose d'un mode de repli CPU plus lent. Développé par Andrei Pemberton avec Coda Lilitari,
collaboratrice d'IA.

<table>
  <tr>
    <td width="50%">
      <h3 align="center">Watermark removed</h3>
      <video src="https://github.com/user-attachments/assets/8cdc075e-7d15-4d04-8fa2-53dd287e5f4c" width="100%"></video>
    </td>
    <td width="50%">
      <h3 align="center">Original</h3>
      <video src="https://github.com/user-attachments/assets/4f032fc7-97da-471b-9a54-9de2a434fa57" width="100%"></video>
    </td>
  </tr>
</table>

## Ce que ce fork améliore

- Un lanceur Windows autonome, indépendant de son emplacement
- Une structure portable prévue pour les mises à jour. v0.1.1 est la limite actuelle d'une
  installation propre manuelle unique dans `C:\FM` : les paquets immuables RC.12/RC.13 ont
  des contrats incompatibles pour l'analyseur des versions et la racine de l'archive. Les
  mises à jour de schéma 2 postérieures à v0.1.1 peuvent être proposées au démarrage de
  l'interface Web et ne sont appliquées que lorsque les métadonnées immuables de la version
  GitHub, le condensat exact du ZIP, l'inventaire interne des fichiers gérés et le marqueur
  final `launcher.dat` concordent
- Un environnement privé CPython 3.13.15 et FFmpeg conservé dans le dossier extrait
- PyTorch 2.13.0 et TorchVision 0.28.0 avec CUDA 13.0 et prise en charge native de la série
  RTX 50 (`sm_120`)
- Une mise à jour de sécurité coordonnée vers pip 26.2.1, Gradio 6.25.0, FastAPI 0.141.1,
  Starlette 1.6.0, Pillow 12.3.0 et Requests 2.34.2, ainsi que le correctif de validation des
  chemins des checkpoints fragmentés de Diffusers 0.40.0 ; Transformers 5.14.1 testé et la
  version stable de FFmpeg `n8.1.2-34-g9b6c8969e0` sont conservés
- Le test borné de DiffuEraser décrit ci-dessous a été répété avec Diffusers 0.40.0 : la sonde
  CUDA synthétique de 22×264×264 a réussi sur une RTX 5070 Ti en préservant exactement les
  pixels hors du masque. Cette preuve ne concerne que cette sonde bornée dans l'environnement
  final ; elle ne constitue pas une validation représentative sur une vidéo réelle
- Sélection de plusieurs vidéos dans l'explorateur, ajout de sélections successives et
  glisser-déposer
- Une commande indépendante **Supprimer les filigranes**, des commandes facultatives Denoise
  et Deblur de NVIDIA à résolution identique et une mise à l'échelle facultative. Le nettoyage
  seul, la mise à l'échelle seule ou toute chaîne compatible peut s'exécuter sans suppression
  de filigrane ; seul un lot dont toutes les étapes sont désactivées est refusé
- Denoise et Deblur peuvent être choisis séparément ou ensemble. La chaîne avancée exécute
  Denoise → Deblur → Upscale et avertit d'une éventuelle perte de texture, de halos,
  d'artefacts d'anneau et de surtraitement
- Une CLI et une API de traitement par lots Python prises en charge par le même service
  `framemend.pipeline` que l'interface Web, avec traitement, récupération, diagnostic,
  préparation des modèles, inspection des licences et annulation
- Quatorze langues sélectionnables dans l'interface Web ; l'anglais reste la langue par défaut
- Quatre moteurs de nettoyage : LaMa, E2FGVI-HQ, ProPainter facultatif et DiffuEraser expérimental
- Unblend, un moteur distinct pour vos propres clips : il recalcule l'image sous un seul
  filigrane mesuré et refuse tout autre filigrane
- Denoise et/ou Deblur NVIDIA VFX facultatifs à la résolution source, suivis séquentiellement
  du Video Super Resolution facultatif avec un seul encodage final. Les maîtres natifs
  `*_clean` sont conservés par défaut ; une option avancée visible permet de les omettre
  uniquement après validation du résultat NVIDIA enchaîné et après qu'une nouvelle validation
  forte a confirmé que le fichier `_clean` généré n'a pas changé. Les maîtres remplacés ou
  modifiés par l'utilisateur sont toujours conservés
- Les coupures franches de scène et les sauts de trajectoire du filigrane scindent l'inférence
  temporelle afin de ne pas mélanger des plans sans rapport ni des positions différentes du
  filigrane dans une même fenêtre du modèle
- Couverture de masque Conservatrice, Standard ou Plus large, avec lissage validé des boîtes
  au sein de chaque scène et récupération bornée des lacunes
- Profils de sortie équilibré, H.264 haute qualité et maître FFV1 sans perte, avec accélération
  NVENC et repli automatique vers x264
- Transmission exacte sans réencodage lorsqu'aucun filigrane n'est détecté
- Copie bit à bit des pistes audio compatibles, avec AAC haute qualité uniquement comme repli
  de compatibilité
- Conservation de la cadence source, des balises de couleur, des métadonnées du conteneur et
  des chapitres lorsque le format de sortie modifié le permet
- Ensemble complet de dépendances Windows verrouillées par hachage, avec vérification SHA-256
  et installation atomique de Python, pip, FFmpeg et des trois fichiers de modèle
- Fichiers d'exécution Microsoft C++ locaux à l'application, afin que PyTorch ne dépende pas
  d'un Visual C++ Redistributable préinstallé
- Caches, modèles, fichiers temporaires, journaux et sorties locaux, sans dépendance à l'AppData
  ni au cache Torch d'un développeur
- Récupération de la fusion audio qui préserve une vidéo déjà nettoyée avec succès
- Manifestes atomiques `batch_state.json` et panneau manuel localisé **Récupérer un lot
  interrompu**, qui revalide les fichiers terminés et ne relance que les travaux en attente
  ou interrompus. Le schéma 3 ajoute de solides condensats des sources et conserve le
  chargement des manifestes récupérables des schémas 1 et 2 sans supprimer les sorties déjà
  terminées. Un contrôle borné du cache Gradio hérité peut confirmer les réécritures limitées
  à l'horodatage sans affaiblir les rejets fondés sur le chemin, la taille ou le contenu modifié
- La validation de récupération et les erreurs bornées sont visibles ; les commandes et un
  verrou d'exécution unique côté serveur empêchent les demandes de reprise en double ;
  l'interface Web ne publie que les sorties nouvellement terminées par la tentative en cours
- Liaison locale de Gradio sur `127.0.0.1` par défaut

## Prérequis CUDA — à lire en premier

| Mode | Besoins | Remarques |
|---|---|---|
| **LaMa (rapide)** | NVIDIA CUDA recommandé, non obligatoire | Dispose d'un repli CPU beaucoup plus lent |
| **E2FGVI-HQ (qualité temporelle)** | **GPU NVIDIA avec pilote CUDA fonctionnel requis** | Option temporelle établie ; le modèle est téléchargé à la demande |
| **ProPainter (haute qualité)** | **NVIDIA CUDA requis** | Pack de modèles non commercial facultatif d'environ 0,19 GiB |
| **DiffuEraser (expérimental)** | **NVIDIA CUDA requis** | Ajoute environ 8,86 GiB après ProPainter ; extrêmement lent ; une sonde CUDA synthétique bornée de 22×264×264 a réussi sur une RTX 5070 Ti, sans constituer une validation représentative sur vidéo réelle |
| **Unblend (votre propre filigrane mesuré)** | NVIDIA CUDA recommandé, non obligatoire | Nécessite un profil privé du filigrane, que FrameMend ne fournit pas |
| **NVIDIA Denoise/Deblur et Video Super Resolution (facultatif)** | **NVIDIA CUDA requis** | NVIDIA VFX 0.1.0.1 épinglé ; la première utilisation exige d'accepter les conditions NVIDIA et télécharge environ 468 MiB |
| **Sortie haute qualité** | GPU et pilote NVIDIA compatibles recommandés | NVENC P7/CQ16 ; repli automatique vers x264 |
| **Maître sans perte** | Encodeur CPU FFV1 inclus | Très grand MKV ; destiné à l'archivage ou au montage |

Le bootstrap corrige l'exécution à **PyTorch 2.13.0+cu130** et TorchVision 0.28.0+cu130,
avec le support natif `sm_120`.
Les utilisateurs n'ont **pas** besoin d'installer CUDA Toolkit, Python au niveau système, Git,
FFmpeg, ou de modifier `PATH`. Ils ont besoin d'un pilote d'affichage NVIDIA courant pour
les modes CUDA.
N'installez pas les dépendances du projet d'origine d'un moteur facultatif dans cet
environnement : DiffuEraser épingle une ancienne version de Torch qui supprimerait le
chemin RTX 50 éprouvé.

L'exécution privée rafraîchie utilise **CPython 3.13.15** et **pip 26.2.1**.
Gradio 6.25.0, FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0 et Requests 2.34.2
remplacent la pile Web/runtime précédente.
Lors de la reconstruction vérifiée de l'environnement, le lanceur conserve une graine de
hachage valide pour le cache d'envoi Gradio, afin que la récupération d'un lot interrompu
puisse continuer à authentifier les envois mis en cache compatibles ; cela n'affaiblit pas
la validation du contenu source.

## Utilisation portable sous Windows en un clic

### Prérequis

- Windows 64 bits 10 22H2 ou Windows 11
- Accès à Internet lors du premier lancement
- Un dossier enregistrable extrait
- Un pilote NVIDIA actuel pour E2FGVI-HQ (et pour un traitement rapide LaMa/NVENC)

### Premiers pas

1. Vérifiez v0.1.1 sur la page Releases, puis téléchargez le paquet initial
   `FrameMend-Portable-Windows-CUDA-v0.1.1.zip`
   et son adjacent
   `.zip.sha256`.
   Ces noms de fichiers ne prouvent pas en elles-mêmes la disponibilité; confirmez
   l'enregistrement immuable de la version et la somme de contrôle avant utilisation.
2. Extrayez l'intégralité du ZIP afin que l'application se trouve dans **`C:\FM`**.
3. Double-cliquez sur **`C:\FM\run.bat`**.
4. Laissez la fenêtre du premier lancement ouverte pendant que l'exécution privée est
   préparée.
5. L'application s'ouvre dans votre navigateur; sélectionnez une vidéo ou un lot entier dans
   la même file d'attente.

Le ZIP contient un dossier de haut niveau court nommé `FM`. Ne lancez pas l'application à
partir de l'intérieur du ZIP.
`C:\FM`, associé aux noms courts de préparation et à la gestion sûre des collisions de
l'application, évite les limites de chemin connues de composants tiers sans imposer
l'activation des chemins longs de Windows à l'échelle du système.
Les nouveaux dossiers par lots automatiques utilisent `b_YYYYMMDD_HHMMSS_xxxxxx`, et les
chemins de sortie et d'envoi générés respectent une limite Windows de 220 unités UTF-16 sans
renommer ou modifier les vidéos sources.

Le petit ZIP initial omet intentionnellement l'environnement de plusieurs gigaoctets et les
poids du modèle.
Au premier démarrage, il télécharge les artefacts vérifiés de **CPython 3.13.15** et de
**pip 26.2.1**, les wheels de **PyTorch 2.13.0+cu130** et TorchVision 0.28.0+cu130 verrouillés
par hachage, ainsi que la version épinglée de FFmpeg `n8.1.2-34-g9b6c8969e0`.
Les packs détecteur et de nettoyage restent sur demande, sont vérifiés par la taille exacte
et SHA-256, et restent à l'intérieur du dossier portable. NVIDIA VFX est également omis.
Après acceptation explicite des conditions distinctes de NVIDIA, la sélection du
post-traitement télécharge et vérifie le wheel officiel `nvidia-vfx` 0.1.0.1 (environ
**468 MiB** téléchargés et **793 MiB** installés) dans `user_data`.
Le ZIP public allégé ne redistribue ni le wheel, ni les DLL, ni les modèles de NVIDIA.
Après le téléchargement ponctuel, le dossier peut être déplacé vers un autre emplacement ou
un autre lecteur sans installer de logiciel à l'échelle du système.

Tous les fichiers mutables restent sous :

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

### Invites de mise à jour de la version portable

Historiquement, RC.12 a été le premier paquet compatible avec le programme de mise à jour ;
RC.11 et les versions antérieures ne pouvaient donc pas le détecter seules. Cette transition
exigeait une installation manuelle de RC.12. Il s'agit d'un contexte historique, et non de
l'instruction d'installation actuelle. L'invite de mise à jour est réglée par défaut sur
**Non** : aucun ZIP de mise à jour n'est téléchargé et aucun fichier d'application géré
n'est modifié sans l'accord explicite de l'utilisateur.

v0.1.1 est la limite actuelle d'une installation propre manuelle unique.
Le vérificateur RC.12/RC.13 n'a pas pu énumérer correctement une réponse GitHub contenant
plusieurs versions, et ces paquets s'attendaient à un dossier en version dans chaque ZIP de
mise à jour.
Installez v0.1.1 manuellement dans `C:\FM` ; v0.1.1 conserve l'analyseur de versions corrigé et la
racine d'archive courte permanente utilisée par les mises à jour automatiques ultérieures.
Ne l'extrayez pas par-dessus une installation en cours. Conservez l'ancien dossier jusqu'à
ce que la nouvelle installation ait commencé avec succès.
Copiez uniquement les sorties terminées ou les paramètres personnels dont vous avez
explicitement besoin, et laissez les packs de modèles se revalider ou se réinstaller.
Ne fusionnez pas `python`, `ffmpeg`, les transactions de mise à jour, les fichiers
temporaires/cache, ou l'état de récupération en attente à partir de l'ancienne installation.

Un ordinateur hors ligne, un délai d'attente, une limite de l'API GitHub, une réponse malformée, une version
mutable, ou vérification échouée ne bloque jamais le démarrage normal; FrameMend enregistre
un diagnostic local limité et ouvre la version installée.
La CLI normale n'invite jamais et n'installe jamais une mise à jour implicitement.

L'application automatique est limitée à une version GitHub exacte et immuable de
`CodaLilitari/framemend-portable`.
Le condensat du ZIP sélectionné doit correspondre aux métadonnées immuables de l'actif GitHub ;
son `UPDATE_MANIFEST.json` doit correspondre à chaque fichier d'application géré, et
`launcher.dat` doit lier ce manifeste exact.
FrameMend prépare et valide l'application avant de remplacer les fichiers gérés, conserve des
copies de retour et installe `launcher.dat` en dernier comme marqueur de validation
avant de rouvrir l'application.

La mise à jour ne possède ni ne supprime jamais `user_data/`, `models/`, `python/` ou
`ffmpeg/`.
Sorties, caches, journaux, manifestes de récupération, marqueurs de conditions acceptées, paquets
de modèles téléchargés, composants optionnels NVIDIA, et le temps d'exécution privé restent
en place.
Si une version ne peut pas être prouvée immuable et cohérente en interne, FrameMend peut la
signaler mais ne pas l'appliquer automatiquement.

Après qu'une mise à jour acceptée a rouvert FrameMend, un contrôle de contrat exclusivement
PowerShell s'exécute avant Python privé, PyTorch ou CUDA.
Il compare le schéma de l'environnement de la version et ses exigences exactes, ainsi que
les identités de Python, pip, PyTorch, TorchVision, FFmpeg et des composants locaux à l'application.
Un temps d'exécution correspondant est réutilisé.
Un environnement obsolète est d'abord reconstruit à partir des dépendances verrouillées par
hachage de la nouvelle version, tandis que le dernier dossier `python/` validé est déplacé dans le dossier
de retour `.fmold` fixe.
FrameMend conserve exactement une génération précédente immédiate d'exécution; le nom fixe à
six caractères conserve une limite de chemin Windows déterministe et vérifiée.
Si la configuration est interrompue après la promotion mais avant que le nouveau marqueur
d'exécution ne soit validé, le prochain lancement restaure la génération `.fmold` validée.
C'est ainsi qu'une version ultérieure peut mettre à niveau PyTorch sans regrouper ou écraser
directement l'environnement privé de plusieurs gigaoctets dans le ZIP de mise à jour allégé.
Les versions épinglées des dépendances de l'édition portable font autorité ; les versions
personnalisées sont prises en charge par des installations depuis les sources dans un
environnement géré séparément, et non en modifiant l'environnement privé portable.

### Diagnostic des pannes

Après le bootstrap et les contrôles préalables, chaque démarrage du serveur d'application écrit un dossier local dans
`user_data/logs/runs/<run-id>/`.
Il contient `console.log` (copie de la sortie de console), `gpu.csv` (télémétrie GPU
périodique), `faults.log` (diagnostic des défauts Python) et `activity.json` (marqueurs de
phase batch/modèle/vidéo).
`status.running.json` existe alors que l'exécution est active et est normalement remplacée
par `status.completed.json` ou `status.failed.json` quand elle se termine.

Ces fichiers restent locaux et ne sont pas téléversés. Les dossiers d'exécution restent
présents jusqu'à leur suppression ; supprimez manuellement ceux devenus inutiles.
Les journaux peuvent contenir des noms de fichiers vidéo et des chemins complets du système
de fichiers ; examinez-les avant de les partager. Un redémarrage forcé, une réinitialisation
du pilote ou une panne système peuvent laisser un `status.running.json` derrière eux.
Cela signifie seulement que l'application n'a pas enregistré d'arrêt normal, et non qu'elle
a causé la panne.

### Créer le lanceur public ou une archive FullOffline locale de développement

Le script de construction destiné aux mainteneurs crée par défaut le petit lanceur initial :

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

Pour le développement local seulement, le mode FullOffline explicite peut pré-assembler le
composant d'exécution principal, FFmpeg et les trois fichiers de modèle principaux :

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

Le script produit une archive ZIP64, une somme de contrôle `.sha256`, un
`PORTABLE_BUILD.json` de schéma 6, un inventaire exact des fichiers gérés
`UPDATE_MANIFEST.json` et le marqueur de validation `launcher.dat` lié au manifeste dans
`dist/`. Il copie une liste explicite de fichiers d'application autorisés au lieu d'empaqueter
l'environnement existant du mainteneur. Les builds de publication refusent un arbre source modifié.
`-AllowDirty` ne produit qu'une phase de démarrage `-DEVELOPMENT-LOCAL-ONLY` non emballée;
il n'émet délibérément ni ZIP, ni somme de contrôle, ni manifeste de mise à jour, ni `launcher.dat`
et ne doit pas être publié.

**FullOffline n'est qu'un outil de développement local.** Les scripts CI et les scripts de
publication ne doivent pas la téléverser.
La limite de publication publique prévue pour v0.1.1 est uniquement le ZIP initial allégé et
son fichier SHA-256, jusqu'à la résolution de la fourniture des sources correspondantes de
FFmpeg, d'un SBOM d'exécution, des droits de redistribution des DLL Microsoft et de chaque
entrée de licence de modèle.

## Modes de nettoyage

### LaMa — rapide

Sur une RTX 5070 Ti, le profil automatique utilise des lots de détection YOLO FP16 de 16 et
des lots LaMa FP32 sûrs de 8.
LaMa peut fonctionner sur CPU, mais le traitement vidéo sera considérablement plus lent.

### E2FGVI-HQ — Qualité temporelle

E2FGVI-HQ traite les images dans l'ordre, par clips qui se chevauchent, afin d'utiliser le
contexte temporel et de réduire le scintillement d'une image à l'autre. Le profil par défaut
pour la RTX 5070 Ti utilise :

- Clips 24 images avec chevauchement de 6 images
- Rayon de voisinage de 5 images et au plus 3 images de référence
- Marge de recadrage stable de 128 pixels
- Rembourrage du masque de 4 pixels, en plus du préréglage de couverture choisi
- Limite de 1,25 million de pixels pour le recadrage rembourré
- Inférence BF16 avec une petite section de convolution déformable en FP32

Le projet E2FGVI-HQ d'origine et son checkpoint sont traités sous **CC BY-NC 4.0** et
sont destinés à un usage non commercial, sauf autorisation séparée.
L'adaptation active FrameMend contient également une source dérivée de FuseFormer dont la
révision comparée ne publie aucune licence.
Le composant combiné E2FGVI-HQ est donc `unverified` et nécessite la reconnaissance de
licence non résolue ainsi que l'acceptation non commerciale; la reconnaissance n'est pas une
autorisation.

Tous les modes temporels arrêtent désormais leurs fenêtres de référence aux coupures franches
de scène détectées et aux limites de la trajectoire du filigrane.
Cela évite d'introduire des plans sans rapport ou un filigrane provenant d'un autre coin dans
une même fenêtre d'inférence temporelle, cause fréquente de déchirures et de reconstructions
fantômes.

### ProPainter — en option de haute qualité

ProPainter utilise la propagation et l'inpainting vidéo fondé sur des transformers pour les
cas de mouvement et de texture plus difficiles.
Son pack vérifié à la demande fait environ **0,19 GiB** et n'est pas inclus dans le ZIP de
démarrage. Passez en revue et acceptez les termes non commerciaux de la licence S-Lab 1.0
avant de l'installer:

```powershell
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — expérimental

DiffuEraser ajoute un raffinement par diffusion après un résultat préalable de ProPainter.
Son propre pack vérifié ajoute environ **8,86 GiB** ; avec la dépendance ProPainter, le
téléchargement facultatif totalise environ **9,05 GiB**.
L'adaptateur portable utilise le SDPA natif de PyTorch, des recadrages bornés à la résolution
native et un déchargement vers le CPU par bloc. Une voie reste ainsi possible sur un GPU de
16 Go, mais ce déchargement la rend extrêmement lente.

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

**Situation de validation :** les manifestes de modèle, les téléchargements récupérables,
l'isolement des dépendances, les importations d'adaptateurs, les limites des clips et
l'intégration du déchargement vers le CPU bénéficient d'une couverture automatisée.
Sous Diffusers 0.40.0, une inférence CUDA synthétique limitée est passée sur une RTX 5070 Ti
au plus petit recadrage pris en charge par le moteur au-dessus de 256 pixels : 22 images à
264×264 avec
PCM en deux étapes.
La charge du modèle a pris 24.643 secondes et l'inférence a pris 19.186 secondes.
Les pixels à l'extérieur du masque correspondaient exactement; l'allocation/réservation
maximale de PyTorch était de **5,716,349,440/5,989,466,112 octets**, et les deux compteurs
sont revenus à 33,554,432 octets après le démontage.
L'utilisation totale signalée par le pilote était de 5 093 Mio avant et de 4 969 Mio
après la sonde.
Il s'agissait d'une sonde synthétique minimale ; elle ne constitue pas une validation
représentative de la qualité visuelle, de la durée ou de la stabilité sur une vidéo réelle.
DiffuEraser reste expérimental et extrêmement lent; utilisez E2FGVI-HQ ou ProPainter pour un
travail fiable.

### Unblend — récupération précise sous votre propre filigrane

Unblend ne repeint pas la zone marquée. Il soustrait le filigrane translucide, répare ce
que l'encodeur vidéo a modifié sur ses bords et ne change jamais les pixels situés en
dehors. Il ne fonctionne que pour le filigrane d'un seul compte et nécessite le profil
privé et mesuré de ce filigrane dans `models/unblend` ; FrameMend n'en fournit et n'en
télécharge aucun. Sans profil, l'interface web n'affiche pas ce moteur.

Unblend lit d'abord le nom du compte dans le filigrane. Les clips portant le filigrane
d'un autre compte sont refusés et restent intacts, et les clips sans filigrane sont
transmis sans réencodage. Il accepte les fichiers d'origine en 1280×704 et 704×1280 à 30
fps, jusqu'à environ 15 secondes. Il ne charge ni le détecteur ni aucun pack de modèles
et n'exige donc aucune confirmation de licence ; la couverture du masque n'a pas d'effet
sur lui.

Lors d'un test mesuré avec l'image réelle connue (1 184 images), la précision sur les
pixels du filigrane était de 44,1 dB PSNR, contre 24,8 dB pour ProPainter et 24,2 dB
pour DiffuEraser. Ce résultat vaut pour le filigrane d'un seul compte et n'est pas un
benchmark général.

## Couverture du masque et stabilisation temporelle

L'interface utilisateur Web expose un choix **Couverture du masque** pour chaque moteur de
nettoyage :

- **Conservatrice** stabilise les détections vérifiées sans rembourrage prédéfini supplémentaire.
  Elle préserve au maximum l'image source, mais peut laisser de faibles bords de filigrane.
- **Standard** est le réglage par défaut et recommandé. Il applique un lissage robuste de la
  boîte au sein de chaque scène, ne récupère que de courtes lacunes de détection étayées et
  ajoute une marge modérée adaptée à la résolution.
- **Plus large** utilise une fenêtre temporelle plus longue, comble des lacunes compatibles
  légèrement plus longues et étend davantage le masque pour les noms d'utilisateur persistants
  ou les bords translucides. Elle demande au moteur de reconstruire une plus grande zone de
  l'image authentique.

Chaque préréglage empêche une détection isolée de créer une trajectoire sur l'ensemble du plan,
s'arrête aux coupures franches de scène et aux sauts de position du filigrane, et refuse de combler
de longues lacunes non supportées.
L'option Plus large n'améliore pas le rappel de YOLO ; elle modifie la récupération temporelle bornée et
élargit les masques autour des détections conservées.

## Nettoyage et mise à l'échelle NVIDIA facultatifs (RC.9)

RC.9 sépare NVIDIA Denoise, Deblur et la mise à l'échelle en commandes indépendantes. Le tout
fonctionne à l'intérieur de cette application portable PyTorch/Gradio; **ComfyUI n'est pas
nécessaire**.
Chaque étape NVIDIA nécessite Windows 64 bits, l'environnement CPython 3.13.15 fourni, un GPU
NVIDIA GeForce RTX avec prise en charge CUDA fonctionnelle et un pilote NVIDIA récent
compatible.
Les pilotes Studio ou Game Ready peuvent fonctionner ; Studio est la recommandation
conservatrice pour les longues charges de travail de création, mais la branche du
pilote n'est pas une garantie de stabilité.

- **Denoise :** désactivé par défaut. Lorsqu'il est activé, son intensité peut être Faible
  (par défaut), Moyenne, Élevée ou Ultra.
- **Deblur :** désactivé indépendamment par défaut, avec sa propre intensité Faible (par
  défaut), Moyenne, Élevée ou Ultra.
- Les deux effets de nettoyage peuvent être activés ensemble. L'interface utilisateur montre
  alors un avertissement avancé sur la perte de texture, les halos, les artefacts d'anneau et le
  surtraitement.
- **Upscale :** désactivé par défaut.
- **Cible :** UHD par défaut, avec des options FHD, QHD, UHD et 1.5x/2x/3x/4x. La source
  n'est jamais déformée ni réduite pour satisfaire une cible.
- **Modèle de mise à l'échelle :** **Standard High** par défaut ; Standard Ultra, Clean-source
  High et Clean-source Ultra sont également disponibles. Les modes Standard conviennent aux
  vidéos compressées courantes ; les modes Clean-source sont destinés aux sources déjà propres
  et à haut débit.
- **Codec:** Auto par défaut. Auto choisit H.264 lorsque les deux dimensions de sortie sont
  au plus 4096 pixels et HEVC lorsque l'une ou l'autre des dimensions est au-dessus de 4096.
  La sélection explicite de H.264 au-delà de cette limite est refusée avec des indications ;
  toute dimension supérieure à 8192 est également refusée.

Le contrôle des conditions NVIDIA apparaît chaque fois que le nettoyage ou la mise à l'échelle est
sélectionné.
La première utilisation nécessite l'acceptation explicite de [NVIDIA Software License
Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[AI Product
Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)
et [Open Model
License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).
L'application télécharge et vérifie ensuite le wheel officiel [`nvidia-vfx`
0.1.0.1](https://pypi.org/project/nvidia-vfx/).
Son téléchargement d'environ 468 MiB occupe près de 793 MiB dans `user_data` ; le ZIP public
allégé ne redistribue ni le wheel, ni les DLL, ni les modèles de NVIDIA.

Les choix de traitement et les noms de sortie sont :

| Traitement | Sortie |
| --- | --- |
| Suppression du filigrane uniquement | `*_clean` |
| Denoise / Deblur direct | `*_dn` / `*_db` |
| Denoise + Deblur directs | `*_dn_db` |
| Mise à l'échelle directe | `*_up` |
| Nettoyage direct + mise à l'échelle | `*_dn_up` / `*_db_up` |
| Denoise + Deblur directs + mise à l'échelle | `*_dn_db_up` |
| Filigrane + nettoyage | `*_clean_dn` / `*_clean_db` |
| Filigrane + Denoise + Deblur | `*_clean_dn_db` |
| Filigrane + mise à l'échelle | `*_clean_up` |
| Filigrane + un nettoyage + mise à l'échelle | `*_clean_dn_up` / `*_clean_db_up` |
| Filigrane + deux nettoyages + mise à l'échelle | `*_clean_dn_db_up` |

Les jetons suffixes compacts sont `_clean` (enlèvement du filigrane), `_dn` (Denoise), `_db`
(Deblur) et `_up` (Upscale), toujours en ordre de traitement.
Les manifestes de récupération existants continuent d'utiliser leurs noms de fichiers exacts
enregistrés.

La suppression du filigrane peut être désactivée pour exécuter uniquement Denoise, uniquement
Deblur, les deux nettoyages, uniquement la mise à l'échelle ou toute chaîne compatible de
nettoyage et de mise à l'échelle.
L'application ne rejette qu'un lot dans lequel la suppression du filigrane, les deux effets
de nettoyage et la mise à l'échelle sont tous désactivés. Les originaux ne sont
jamais modifiés.

Lorsque la suppression du filigrane est activée, toutes les vidéos sont nettoyées
séquentiellement. Par défaut, chaque maître natif `*_clean` est publié en premier.
Décochez **Conserver le maître sans filigrane** pour omettre ce fichier généré une fois le
résultat dérivé de NVIDIA validé et après qu'une nouvelle validation forte a confirmé que le
fichier `_clean` généré n'a pas changé. FrameMend ne supprime jamais un fichier remplacé ou
modifié par l'utilisateur.
Le détecteur et le moteur de nettoyage sont ensuite entièrement libérés avant le démarrage
d'un worker NVIDIA isolé. Pour chaque image, il exécute strictement :

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

Denoise → Deblur → Upscale est une inférence d'ingénierie FrameMend.
NVIDIA documente Denoise et Deblur comme des opérations de même résolution et identifie
Deblur comme utile avant la super résolution, mais il ne prescrit pas l'ordre des deux
effets de nettoyage.
L'application de Deblur à un contenu bruité peut amplifier les artefacts ; inspectez avec soin
un résultat utilisant les deux nettoyages.

Le nettoyage précède la mise à l'échelle, mais aucun intermédiaire de nettoyage NVIDIA n'est
enregistré lorsque la mise à l'échelle suit. Le maître natif `*_clean` est conservé par
défaut.
Si l'option de conservation est décochée, FrameMend ne supprime ce fichier généré qu'après
validation du résultat dérivé de NVIDIA et après qu'une nouvelle validation forte a confirmé
que le fichier `_clean` généré n'a pas changé. Il ne supprime jamais un fichier remplacé ou
modifié par l'utilisateur. En cas d'échec, d'annulation ou d'erreur fatale de configuration
NVIDIA, il affiche le maître propre validé conservé comme solution de repli et le laisse
récupérable. Les traitements limités au filigrane conservent toujours leur sortie. Si la
suppression du filigrane est désactivée, le worker reçoit directement la source intacte.

La sortie H.264 utilise NVENC lorsque le contrôle préalable réussit ; HEVC utilise l'encodeur HEVC NVENC
correspondant et le marquage `hvc1` pour la compatibilité MP4.
Si le contrôle préalable de NVENC échoue, la console et les journaux signalent clairement le
repli correspondant vers x264 ou x265 logiciel. Les dérivés NVIDIA restent **avec perte** même lorsque
le conteneur est MKV.
L'audio compatible, les métadonnées, les chapitres et les flux auxiliaires sont conservés
lorsque le conteneur de sortie le permet.

Video Super Resolution peut reconstruire des détails fins plausibles ; il ne peut pas
récupérer des informations qui n'ont jamais été présentes dans la source.
L'API Python de NVIDIA est appliquée image par image ; cette intégration ne prétend donc pas avoir de
conscience temporelle.
Conservez l'original et, lorsque l'enlèvement du filigrane est activé, le maître natif
`*_clean` comme source d'archives et d'édition.
Inspectez les dérivés pour détecter les problèmes sur les visages, le texte, les lignes fines,
les mouvements rapides, le lissage excessif et les artefacts d'anneau.

Le parcours NVIDIA initial prend en charge les entrées SDR 8 bits, à pixels carrés, sans
rotation et à cadence constante.
Les sources HDR ou 10 bits, à cadence variable, pivotées ou anamorphiques sont ignorées plutôt que
converties ou déformées silencieusement.
Pour les entrées acceptées, le pipeline RGB utilise une plage de couleurs et une matrice de
conversion explicites déterminées par la source, plutôt que les valeurs implicites de FFmpeg.
Consultez l'[API Python de NVIDIA](https://docs.nvidia.com/maxine/vfx-python/latest/api.html)
et la documentation de [Video Super Resolution](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
pour connaître les contraintes sous-jacentes de l'API et des filtres.

La précédente mise en œuvre à deux effets de nettoyage suivis d'une mise à l'échelle a réussi
son test borné RC.8 le 2026-08-03 sur une RTX 5070 Ti.
La nouvelle chaîne à trois effets de RC.9, Denoise → Deblur → Upscale, a réussi séparément
sa [matrice RTX 5070 Ti bornée](docs/validation/rc9-rtx-5070-ti.md) à la même date : trois séries
consécutives à chaîne complète, modes de nettoyage uniquement, HEVC au-dessus de 4096,
annulation et récupération, contrôles audio et de cadence, arrêt du worker et libération de
la VRAM, le tout sans OOM ni réinitialisation du pilote.
L'inspection visuelle synthétique a révélé un lissage visible des bords et un léger
halo ou artefact d'anneau après la chaîne complète ; le parcours combiné reste donc une option
avancée, dépendante de la source plutôt qu'une recommandation de qualité universelle.

## Qualité de sortie et préservation de la source

L'interface Web utilise par défaut **Haute qualité — recommandé**.
Sur les systèmes CUDA, cela utilise NVENC P7, CQ16, l'analyse multipasse en pleine
résolution et aucun plafond de débit dérivé de la source.
Il s'agit toujours de H.264 et donc d'un encodage avec perte, mais aucun redimensionnement ni
mise à l'échelle n'est appliqué pendant l'encodage de suppression du filigrane.
Le nettoyage et la mise à l'échelle NVIDIA facultatifs utilisent leur propre encodage final
unique. Le profil équilibré de suppression du filigrane conserve le comportement P6/CQ18,
plus petit et plus rapide.

**Maître sans perte** stocke les images BGR nettoyées en FFV1 niveau 3 dans un MKV.
Il n'introduit pas une autre génération vidéo avec perte, mais les fichiers sont très
volumineux et la lecture native sous Windows ou dans un navigateur est limitée ; VLC, mpv, FFmpeg ou un
éditeur compatible FFV1 est recommandé.

Lorsque le détecteur ne trouve aucun filigrane dans aucune image décodée, une sortie normale
est copiée octet par octet vers son nom `_clean` dans le même conteneur, au lieu d'être décodée et encodée
à nouveau.
Si le maître MKV sans perte est sélectionné, les flux d'origine sont remultiplexés sans perte en
MKV sans réencodage.
Pour les vidéos éditées, l'audio source compatible est copié en flux sans réencodage; la
conversion AAC n'est utilisée que lorsque le conteneur de sortie ne peut pas accepter le
codec audio original.

## Traitement vidéo par lots

Utilisez **Parcourir et ajouter des vidéos** pour ouvrir le sélecteur de fichiers
multifichier Windows.
Maintenez Ctrl ou Maj pour sélectionner plusieurs fichiers, cliquez à nouveau sur le bouton
pour ajouter une autre sélection, ou faites glisser plusieurs fichiers MP4, MOV, AVI ou MKV
dans la liste.
Laissez **Supprimer les filigranes** activé pour nettoyer le lot, ou désactivez-le pour le
nettoyage NVIDIA direct, la mise à l'échelle ou les deux. Cliquez ensuite une fois sur
**Traiter les vidéos sélectionnées**.

Le dossier permanent est affiché dans l'interface utilisateur Web. Les lots portables sont
stockés sous :

```text
<portable-folder>\user_data\gradio_outputs\
b_YYYYMMDD_HHMMSS_xxxxxx\
```

Une interface Web exécutée depuis les sources utilise par défaut
`<repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\`, ou sur le même chemin sous
`FRAMEMEND_DATA_DIR` lorsque cette variable est définie.
La CLI prise en charge utilise par défaut `user_data\cli_outputs\b_<timestamp>_<id>\` ;
`--output-dir` sélectionne un répertoire batch et `--output` nécessite exactement une entrée
résolue.

Lorsque la suppression est activée, les vidéos s'exécutent successivement pour maintenir la
mémoire GPU stable pendant que le détecteur et le moteur de nettoyage sélectionné restent chargés pour
la phase de nettoyage.
En mode direct NVIDIA, ni l'un ni l'autre n'est chargé : les entrées d'origine sont
transmises à un worker NVIDIA isolé, qui charge une seule fois les effets sélectionnés pour
toute la file, puis s'arrête.
Dès qu'une vidéo se termine, elle apparaît dans la liste des fichiers complétés et reste
dans le dossier de sortie affiché.
Les sorties propres normales conservent le suffixe de conteneur source, comme
`name_clean.mp4` ou `name_clean.mov`; les maîtres sans perte utilisent `name_clean.mkv`.
Les suffixes numériques ne sont ajoutés que pour les collisions. L'interface utilisateur web
n'attend plus et ne crée plus de ZIP combiné des résultats.

Lorsque l'enlèvement du filigrane et l'une ou l'autre des étapes NVIDIA sont activés,
l'application crée les sorties propres natives, décharge le moteur de suppression, puis traite tous les
éléments réussis dans une phase NVIDIA.
Elle conserve ces maîtres par défaut ; décochez l'option de conservation pour ne garder que les
dérivés NVIDIA validés, après qu'une nouvelle validation forte a également confirmé que le
fichier `_clean` généré n'a pas changé. Le suffixe exact suit le tableau ci-dessus.
Aucun intermédiaire NVIDIA de nettoyage seulement n'est enregistré.

Lorsque l'élimination du filigrane est désactivée, les entrées originales vont directement à
l'étape ou aux étapes NVIDIA sélectionnées.
Il n'y a pas d'intermédiaire `name_clean.*`, et chaque original reste intact.

Utilisez **Arrêter le lot actuel** pour demander l'annulation sans attendre le reste de la file
d'attente GPU.
Pendant le traitement NVIDIA, le superviseur vérifie ce signal et termine en toute sécurité
l'arborescence des processus du worker ; toutes les sorties terminées, les maîtres
propres natifs et les entrées originales demeurent disponibles.
Une annulation ou une erreur fatale de configuration NVIDIA affiche systématiquement les
maîtres propres validés conservés comme solutions de repli et les laisse récupérables.
Si un nettoyage ou un téléchargement vérifié est en cours, il s'arrête de manière
coopérative au prochain point sûr.

### Récupération de lots interrompus

Le pipeline partagé par l'interface Web et la CLI écrit atomiquement un `batch_state.json`
de schéma 3 après la
configuration et après chaque élément ou étape validé.
Il enregistre les paramètres exacts, les empreintes digitales des sources, les sorties
prévues, les validations terminées, les échecs, l'annulation et les travaux en cours.
Lors d'un lancement ultérieur, le panneau localisé **Récupérer un lot interrompu** n'est
affiché que lorsqu'un manifeste récupérable existe.

La récupération est toujours manuelle. **Reprendre** restaure exactement les paramètres
enregistrés, revalide les sorties existantes, conserve les fichiers valides terminés et ne
relance que les travaux en attente ou interrompus.
**Ignorer** marque le lot comme abandonné sans supprimer les sources, les sorties, les
journaux ou le manifeste. Un élément échoué plus tard ne supprime jamais un résultat validé
plus tôt.
Les nouveaux manifestes conservent une identité SHA-256 forte pour chaque source. Une
réécriture limitée à l'horodatage n'est acceptée que lorsque les octets correspondent encore à cette
identité.
Le chemin de compatibilité Web de RC.11 se limite à un cache de téléchargement Gradio
configuré et vérifie son condensat enregistré ; les chemins arbitraires et les changements de chemin, de
taille ou de contenu arbitraires restent rejetés.
Les manifestes de schéma-1 et de schéma-2 récupérables restent chargeables et se mettent à
niveau atomiquement pour le schéma 3 sur l'écriture suivante. Les utilisateurs de CLI
exécutent `framemend recover`.

Pendant la récupération, Reprendre, Ignorer et le sélecteur sont désactivés, et un verrou
d'exécution unique côté serveur rejette les demandes en double.
Les détails relatifs à la validation et à la défaillance limitée sont indiqués dans la zone
d'état.
Seuls les fichiers nouvellement complétés par la tentative actuelle sont publiés à
l'interface utilisateur Web; les anciennes sorties validées restent dans leur dossier
affiché sans être republiées.

Les dossiers de lot par défaut et Web conservent `batch_state.json` à côté de leurs médias.
Les destinations CLI `--output-dir` ou `--output` réutilisées conservent des enregistrements
de récupération sans collision dans `.fm-b\<batch-id>.json` ; utilisez
`framemend recover --root <output-folder>` pour les énumérer.
Les anciens enregistrements `processed_*\batch_state.json` et
`.framemend-batches\<batch-id>\batch_state.json` restent lisibles en place; la récupération
ne renomme jamais leurs sorties validées.

## Ligne de commande prise en charge et pipeline Python

Les utilisateurs de l'édition portable exécutent **`framemend-cli.bat`**. Les utilisateurs
depuis les sources ou d'un paquet installé exécutent `framemend` ou `python -m framemend`.
Les commandes prises en charge sont :

- `framemend process`
- `framemend recover`
- `framemend doctor`
- `framemend models status|install`
- `framemend licenses [--json]`
- `framemend web [--open-browser]`

`process` accepte plusieurs fichiers ou répertoires, recherche les répertoires
sans récursion sauf si `--recursive` est fourni, et prend en charge la suppression du
filigrane, l'un des effets de nettoyage ou les deux, la mise à l'échelle et chaque
chaîne supportée.
La CLI n'accepte jamais implicitement les conditions des composants. Consultez la [référence complète
de la CLI](docs/cli-reference.md) pour les options, les règles de sortie, les exemples, la
récupération et les codes de sortie.

L'interface Web, la CLI et l'API de traitement par lots Python sont des adaptateurs autour de
`framemend.pipeline`.
RC.9 a effectué une rupture propre de l'espace de noms : il n'existe ni couche de compatibilité
pour importer `sorawm`, ni alias `SoraWM`, ni repli pour les variables d'environnement `SORAWM_*`.
Les données de lots récupérables existantes sont migrées pour la conservation des données,
et non la compatibilité avec l'API. Voir le [guide du développeur](docs/developer-guide.md).

## Langues de l'interface Web

Le sélecteur en haut de la page locale fournit :

- English (`en`, default)
- Russian / Русский (`ru`)
- Ukrainian / Українська (`uk`)
- German / Deutsch (`de`)
- Modern Choctaw / Chahta Anumpa (`cho`)
- Simplified Chinese / 简体中文 (`zh-Hans`)
- Traditional Chinese / 繁體中文 (`zh-Hant`)
- Japanese / 日本語 (`ja-JP`)
- Korean / 한국어 (`ko-KR`)
- Latin American Spanish / Español — Latinoamérica (`es-419`)
- Brazilian Portuguese / Português — Brasil (`pt-BR`)
- French / Français (`fr-FR`)
- Thai / ไทย (`th-TH`)
- Vietnamese / Tiếng Việt (`vi-VN`)

Ce sont les quatorze langues sélectionnables dans l'application.
L'anglais reste la langue par défaut ; le chinois simplifié et le chinois traditionnel sont
sélectionnables indépendamment au lieu d'être déduits du navigateur ou de la langue du
système d'exploitation.

La [page de lancement de Sora 2](https://openai.com/index/sora-2/) d'OpenAI documente le
déploiement initial aux États-Unis et au Canada, mais ne publie aucun chiffre de popularité
par pays. Un [article contemporain de TechCrunch](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
indique que le lancement Android historique a couvert les États-Unis, le Canada, le Japon,
la Corée du Sud, Taïwan, la Thaïlande et le Vietnam. OpenAI a également publié des
informations localisées sur Sora 2 en [japonais](https://openai.com/ja-JP/index/sora-2/),
[coréen](https://openai.com/ko-KR/index/sora-2/),
[espagnol latino-américain](https://openai.com/es-419/index/sora-2/),
[portugais brésilien](https://openai.com/pt-BR/index/sora-2/),
[français](https://openai.com/fr-FR/index/sora-2/),
[thaï](https://openai.com/th-TH/index/sora-2/) et
[vietnamien](https://openai.com/vi-VN/index/sora-2/). Cet ensemble de langues vise à couvrir
les marchés de lancement et un public plus large ; il ne constitue ni un classement vérifié
de popularité, ni une preuve d'approbation ou de déploiement propre à un pays. Ces pages
localisées d'OpenAI indiquent désormais que l'expérience Sora d'origine a été arrêtée le
26 avril 2026 ; elles n'établissent donc pas la disponibilité actuelle du produit.

La localisation de Choctaw utilise l'orthographie contemporaine de la nation Choctaw où un
équivalent documenté est disponible et conserve des termes techniques anglais clairs où
aucun terme logiciel normalisé n'a pu être vérifié.
L'examen communautaire est le bienvenu.

## Installation depuis les sources

Le lanceur portable ci-dessus est recommandé pour les utilisateurs de Windows. Les
développeurs peuvent à la place effectuer une installation depuis les sources avec
[uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

La source de référence reproductible est CPython 3.13.15. Sur les systèmes Windows/Linux
x86-64 pris en charge, ce projet sélectionne PyTorch 2.13.0 avec CUDA 13.0.
FFmpeg doit être installé ou placé dans `ffmpeg/` pour un environnement source manuel.

Exécutez la commande Web prise en charge sans ouvrir de navigateur :

```bash
python -m framemend web
```

Ajoutez `--open-browser` uniquement si vous souhaitez ouvrir le navigateur. Le `run.bat`
portable reste le lanceur
orienté navigateur.

Utilisation par lots de Python supportée :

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

## Options avancées

Les variables par défaut portatives sont appropriées pour un RTX 5070 Ti. Les variables
d'environnement optionnelles comprennent :

- `FRAMEMEND_DETECTION_BATCH_SIZE`
- `FRAMEMEND_INPAINT_BATCH_SIZE`
- `FRAMEMEND_UNBLEND_BATCH_SIZE`
- `FRAMEMEND_USE_NVENC=0` pour forcer le logiciel x264
- `FRAMEMEND_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `FRAMEMEND_MASK_COVERAGE=conservative|standard|wider`
- `FRAMEMEND_NVENC_PRESET`, `FRAMEMEND_NVENC_CQ` et `FRAMEMEND_NVENC_MULTIPASS`
- `FRAMEMEND_GRADIO_PORT` pour demander un port local fixe
- `FRAMEMEND_E2FGVI_CLIP_LENGTH`
- `FRAMEMEND_E2FGVI_OVERLAP`
- `FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE`
- `FRAMEMEND_E2FGVI_MAX_REFS`
- `FRAMEMEND_E2FGVI_ROI_MARGIN`
- `FRAMEMEND_E2FGVI_MASK_PADDING`
- `FRAMEMEND_E2FGVI_MAX_ROI_PIXELS`
- `FRAMEMEND_E2FGVI_BF16`
- `FRAMEMEND_E2FGVI_COMPILE`

## Ensemble de données

L'auteur original a publié l'ensemble de données du détecteur étiqueté sur [Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset).

## Licence et avis

> **Audit technique de conformité, et non avis juridique.** Les entrées non
> résolues demeurent non résolues; FrameMend Portable v0.1.1 n'est pas représentée comme étant
> entièrement approuvée.
> Accepter des conditions ou reconnaître un avertissement n'accorde pas d'autorisation et ne
> remplace pas un examen des droits pour l'utilisation et la redistribution prévues.

FrameMend Portable reste un fork sous licence Apache-2.0 de SoraWatermarkCleaner par
linkedlist771. Le fichier racine [LICENSE](LICENSE) est conservé.
FrameMend Portable est indépendant et n'est ni affilié ni approuvé par linkedlist771, OpenAI
ou NVIDIA.
Les composants facultatifs et d'exécution conservent leurs propres licences et leur
statut non résolu:

- Ultralytics reste temporairement distribué sous AGPL-3.0, avec le texte complet de l'AGPL
  et l'emplacement de la source inclus. Les droits relatifs aux poids du détecteur restent non résolus ; la
  position de distribution de l'AGPL ne les résout pas.
- L'adaptation de FrameMend E2FGVI comprend une source dérivée de FuseFormer dont la
  révision comparée ne publie aucune licence; la cartographie des sources de ProPainter/RAFT
  et de DiffuEraser modifiée n'est pas entièrement épinglée. Ces composants restent
  `unverified`. Les composants de Stable Diffusion ont leurs propres conditions OpenRAIL, et
  NVIDIA VFX nécessite des termes NVIDIA séparés.
- Les codes LaMa/Big-LaMa et SpyNet/OpenMMLab et la provenance du poids sont enregistrés
  séparément. Une licence de code n'est pas automatiquement une licence pour les poids de
  modèle; les entrées restent `unverified` où les droits de poids ne sont pas établis
  indépendamment.
- Le dépôt de poids de PCM épinglé ne déclare aucune licence. Son statut n'est pas résolu,
  pas Apache-2.0.
- La version portable de FFmpeg est sous GPL. FullOffline reste un outil de développement local
  et n'est pas un actif de publication publique.

Examinez le périmètre des licences et des sources dans [LICENSE_SCOPE.md](LICENSE_SCOPE.md),
le fichier complet [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), le manifeste lisible par
machine [THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json) et l'[audit technique des
licences v0.1.0](docs/license-audit/windows-cuda-v0.1.0.md), daté, avant toute utilisation, redistribution ou
déploiement commercial.

## Citation

Veuillez conserver la citation du projet original :

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## Remerciements

- **linkedlist771** pour le projet et le détecteur SoraWatermarkCleaner d'origine
- **Andrei Pemberton** ([@andreipemberton](https://github.com/andreipemberton)) et
  **Coda Lilitari** (collaboratrice de programmation IA) pour
  l'environnement portable Windows de ce fork, l'optimisation CUDA de la série RTX 50, la
  file de lots avec publication progressive, les quatorze langues sélectionnables dans
  l'interface Web, l'intégration de quatre moteurs, la sécurité temporelle par scène et
  trajectoire, les packs de modèles facultatifs vérifiés, le nettoyage et la mise à l'échelle
  séquentiels NVIDIA VFX, la récupération des lots interrompus, les profils de sortie qui
  préservent la source, la voie NVENC et les améliorations de fiabilité
- [IOPaint](https://github.com/Sanster/IOPaint) pour l'intégration LaMa sur laquelle le
  chemin d'exécution focalisé est basé
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) pour l'architecture de peinture temporelle
- [ProPainter](https://github.com/sczhou/ProPainter) et
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser) pour leurs architectures
  optionnelles d'image vidéo
- [NVIDIA Video
  Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html) pour
  l'exécution optionnelle de la vidéo Super Resolution sous licence distincte. Ce projet
  n'est ni soutenu ni affilié à NVIDIA.
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) pour la détection d'objets
