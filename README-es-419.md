# FrameMend Portable

> **v0.1.1 — solo migración de cuenta:** el repositorio canónico es [CodaLilitari](https://github.com/CodaLilitari)/[framemend-portable](https://github.com/CodaLilitari/framemend-portable).
> Según el responsable del proyecto, ambas cuentas de GitHub están restringidas. Los enlaces siguientes identifican los archivos previstos; no demuestran su publicación ni el acceso público.
> Los paquetes existentes no cambian de cuenta automáticamente. Extraiga un ZIP verificado en una carpeta nueva y conserve la instalación anterior; consulte la [migración manual](docs/account-migration.md). Un paquete entregado localmente puede instalarse sin acceso público a GitHub, aunque la descarga de componentes al primer inicio sigue requiriendo conexión.
> El código de procesamiento y las dependencias no cambian. Las pruebas de v0.1.0 y las capturas de RC.14 son históricas; no se afirma haber realizado nuevas pruebas de GPU.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

> **Aviso de modificación:** Este README se modificó a partir de
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> en el fork FrameMend Portable; consulte [CHANGELOG.md](CHANGELOG.md).

**Eliminador de marcas de agua de Sora para Windows: un fork portátil independiente,
optimizado para GPU NVIDIA GeForce RTX con aceleración CUDA y limpieza temporal ampliada.**

> **Identidad de la versión estable v0.1.1:** la etiqueta de lanzamiento es `windows-cuda-v0.1.1`,
> con `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` y su archivo `.zip.sha256` adyacente
> como los únicos activos binarios públicos elegibles.
> Cuando estén disponibles, descargue esos archivos con el nombre exacto desde la
> [página Releases](https://github.com/CodaLilitari/framemend-portable/releases); no use
> los archivos de código fuente que GitHub genera automáticamente como aplicación portátil.
> Este documento no establece por sí solo que un activo esté disponible actualmente; verifique
> el registro inmutable de la versión y la suma de comprobación en la página Releases.
> La evidencia acotada de v0.1.0 se registra en las
> [notas de lanzamiento](docs/release-notes/windows-cuda-v0.1.0.md); no establece garantías universales de
> hardware, estabilidad, compatibilidad o calidad visual.
> **Advertencia técnica sobre licencias:** El inventario de 20 componentes de v0.1.0 registra
> 9 entradas verificadas y 11 sin verificar, incluidos los pesos del detector, los pesos de
> PCM y el hallazgo activo de código derivado de E2FGVI/FuseFormer. Esto no es asesoramiento
> legal y esta compilación no se presenta como completamente autorizada en materia de
> licencias. Confirmar una advertencia solo deja constancia de que se revisó; no crea
> permisos, subsana un problema de licencia ni concede derechos adicionales.
>
[English](README.md) | [Русский](README-ru.md) | [Українська](README-uk.md) |
[Deutsch](README-de.md) | [Chahta Anumpa](README-cho.md) |
[简体中文](README-zh.md) | [繁體中文](README-zh-Hant.md) |
[日本語](README-ja.md) | [한국어](README-ko.md) |
**Español — Latinoamérica** | [Português — Brasil](README-pt-BR.md) |
[Français](README-fr.md) | [ไทย](README-th.md) | [Tiếng Việt](README-vi.md)

**Documentación:** [Guía completa del usuario de Windows](docs/windows-user-guide.md) ·
[Inicio rápido visual para Windows](docs/windows-quick-start.md) · [Guía portátil detallada de
un clic](one-click-portable.md) · [Referencia de la CLI](docs/cli-reference.md) · [Interfaces
de código fuente, Python y Web](docs/developer-guide.md) · [Notas de la versión
v0.1.0](docs/release-notes/windows-cuda-v0.1.0.md)

> **Aviso de fork independiente:** FrameMend Portable es un fork independiente de
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner), creado por
> **linkedlist771** y distribuida bajo Apache-2.0.
> No está afiliado ni respaldado por linkedlist771, OpenAI ni NVIDIA.
> La portabilidad de este fork para Windows, el perfil CUDA de la serie RTX 50, la
> cola por lotes, la ruta de limpieza de cuatro motores, la limpieza temporal avanzada de
> escena/pista segura, el procesamiento opcional de limpieza VFX de NVIDIA y SuperResolution
> de vídeo, la ruta NVENC, la recuperación interrumpida por lotes y el endurecimiento de la
> preservación de la fuente fueron desarrollados por **Andrei Pemberton**
> ([@andreipemberton](https://github.com/andreipemberton)) en colaboración con **Coda Lilitari**,
> colaboradora de programación con IA.
> El repositorio y las versiones del fork FrameMend son mantenidos y publicados por
> Andrei Pemberton.

FrameMend Portable detecta la marca de agua móvil de Sora con un modelo YOLO y reconstruye
la región detectada. Úselo solo con videos propios o que tenga autorización para modificar.

El historial de desarrollo del fork se documenta en [CHANGELOG.md](CHANGELOG.md).

**Descripción del proyecto:** FrameMend Portable es un eliminador de marcas de agua de Sora
independiente y portátil para Windows, con procesamiento por lotes de varios archivos, salidas
limpias individuales, LaMa, E2FGVI-HQ, ProPainter, DiffuEraser experimental, perfiles de
salida NVENC que preservan la fuente y maestros sin pérdida, limpieza NVIDIA VFX opcional
a la misma resolución y ampliación opcional, ajustes CUDA para la serie RTX 50, limpieza temporal ampliada,
recuperación manual de lotes interrumpidos y catorce idiomas seleccionables en la interfaz Web.
CUDA es necesario para todos los motores temporales y el procesamiento VFX de NVIDIA; LaMa
tiene una alternativa por CPU más lenta. Desarrollado por Andrei Pemberton con la colaboración
de la IA Coda Lilitari.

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

## Lo que mejora este fork

- Un lanzador de Windows independiente de la ubicación
- Un diseño portátil preparado para actualizaciones. v0.1.1 es el límite actual para una
  instalación limpia manual única en `C:\FM`: los paquetes inmutables RC.12/RC.13 tienen
  contratos incompatibles para el analizador de versiones y la raíz del archivo. Las
  actualizaciones de esquema 2 posteriores a v0.1.1 se pueden ofrecer al iniciar Web y se aplican solo después de
  los metadatos inmutables de la versión de GitHub, el resumen exacto del ZIP, el inventario
  interno de archivos administrados y el marcador de commit final de `launcher.dat` coinciden
- Un entorno de ejecución privado CPython 3.13.15 y FFmpeg dentro de la carpeta
  extraída
- PyTorch 2.13.0 y TorchVision 0.28.0 en CUDA 13.0, con soporte RTX de la serie 50 nativa
  (`sm_120`)
- Una actualización coordinada de seguridad del entorno a pip 26.2.1, Gradio 6.25.0,
  FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0 y Requests 2.34.2, además de la corrección
  de validación de rutas para checkpoints fragmentados de Diffusers 0.40.0; se conservan
  Transformers 5.14.1 y la compilación estable de FFmpeg `n8.1.2-34-g9b6c8969e0`
- La prueba acotada de DiffuEraser descrita más adelante se repitió con Diffusers 0.40.0:
  la sonda CUDA sintética de 22×264×264 pasó en una RTX 5070 Ti y conservó exactamente los
  píxeles fuera de la máscara. Es evidencia del entorno final solo para esa sonda acotada,
  no una validación representativa con video real
- Selección de varios videos mediante el explorador, posibilidad de añadir más selecciones
  y compatibilidad con arrastrar y soltar
- Un control independiente **Eliminar marcas de agua**, controles opcionales de Denoise y
  Deblur de NVIDIA a la misma resolución y ampliación opcional. Se admite solo limpieza,
  solo ampliación o cualquier cadena compatible sin eliminar marcas de agua; únicamente se
  rechaza un lote cuando todas las etapas de procesamiento están desactivadas
- Denoise y Deblur se pueden seleccionar de forma independiente o juntos. La cadena avanzada
  ejecuta Denoise → Deblur → Upscale y advierte sobre una posible pérdida de textura,
  halos, artefactos de anillo y sobreprocesamiento
- Una API por lotes compatible con CLI y Python respaldada por el mismo servicio
  `framemend.pipeline` que la interfaz de usuario web, incluyendo procesamiento,
  recuperación, diagnóstico, preparación de modelos, inspección de licencias y cancelación
- Catorce idiomas seleccionables en la interfaz Web; el inglés siempre es el predeterminado
- Cuatro motores de limpieza: LaMa, E2FGVI-HQ, ProPainter opcional, y DiffuEraser
  experimental
- Unblend, un motor aparte para sus propios clips: calcula la imagen que hay debajo de
  una única marca medida y rechaza cualquier otra marca
- Opcional NVIDIA VFX Denoise y/o Deblur en la resolución de origen, seguido secuencialmente
  por Video Super Resolution opcional con una sola codificación final. Los archivos maestros nativos `*_clean`
  se mantienen por defecto; una opción avanzada visible puede omitirlos solo después de que
  se valide el resultado NVIDIA encadenado y una nueva validación sólida confirme que el
  archivo `_clean` generado sigue sin cambios. Los maestros sustituidos o editados por el
  usuario siempre se conservan
- Los cortes bruscos de escena y los saltos de trayectoria de la marca de agua dividen la
  inferencia temporal, para que no se mezclen tomas sin relación ni posiciones distintas de
  la marca de agua en una misma ventana del modelo
- Cobertura de máscaras conservadoras, estándar y más anchas con alisado de caja local de
  escena validado y recuperación de huecos delimitados
- Perfiles de salida H.264 y FFV1 sin pérdida, equilibrados y de alta calidad, con
  aceleración NVENC y retroceso automático x264
- Transferencia exacta sin recodificación cuando no se detecta ninguna marca de agua
- Copia bit a bit del audio compatible, con AAC de alta calidad solo como alternativa de
  compatibilidad
- Tasa de fotogramas de origen, etiquetas de color, metadatos de contenedor y capítulos
  conservados donde el formato de salida editado permite
- Un completo conjunto de dependencias de Windows hash-locked más verificación SHA-256 e
  instalación atómica para Python, pip, FFmpeg, y los tres archivos de modelo
- Archivos de entorno Microsoft C++ locales a la aplicación, por lo que PyTorch no depende
  de un redistribuible Visual C++ preinstalado
- Cachés, modelos, archivos temporales, registros y salidas locales, sin dependencia de la
  caché AppData o Torch de un desarrollador
- Recuperación de fusión de audio que preserva un vídeo limpiado con éxito
- Manifiestos atómicos `batch_state.json` y un panel localizado **Recuperar lote interrumpido**
  que vuelve a validar los archivos terminados y reintenta solo el trabajo pendiente o
  interrumpido. El esquema 3 agrega resúmenes criptográficos sólidos de las fuentes y mantiene
  cargables los manifiestos recuperables de esquema 1 y 2 sin descartar las salidas terminadas.
  Una comprobación limitada de la caché heredada de Gradio puede demostrar reescrituras solo
  de marca temporal sin debilitar el rechazo por ruta, tamaño o contenido modificado.
- La validación de la recuperación y los errores delimitados son visibles; los controles y
  un bloqueo de ejecución única del lado del servidor evitan que se dupliquen las solicitudes
  de reanudación; la interfaz de usuario Web publica sólo las salidas recién completadas por
  el intento de reanudación actual
- Gradio se enlaza de forma predeterminada solo localmente en `127.0.0.1`

## Requisito de CUDA: lea esto primero

| Modo | Requisito | Notas |
|---|---|---|
| **LaMa (rápido)** | NVIDIA CUDA recomendado, no obligatorio | Tiene una alternativa por CPU mucho más lenta |
| **E2FGVI-HQ (calidad temporal)** | **Se requiere una GPU NVIDIA con un controlador CUDA funcional** | Opción temporal establecida; el modelo se descarga bajo demanda |
| **ProPainter (alta calidad)** | **Se requiere NVIDIA CUDA** | Paquete de modelos no comercial opcional de ~0.19 GiB |
| **DiffuEraser (experimental)** | **Se requiere NVIDIA CUDA** | Agrega ~8.86 GiB después de ProPainter; es extremadamente lento; una sonda CUDA sintética acotada de 22×264×264 pasó en una RTX 5070 Ti, pero no representa una validación con video real |
| **Unblend (su propia marca medida)** | NVIDIA CUDA recomendado, no obligatorio | Necesita un perfil privado de la marca que FrameMend no incluye |
| **NVIDIA Denoise/Deblur y Video Super Resolution (opcional)** | **Se requiere NVIDIA CUDA** | NVIDIA VFX 0.1.0.1 fijado; el primer uso exige aceptar los términos de NVIDIA y descarga unos 468 MiB |
| **Salida de alta calidad** | Se recomienda una GPU y un controlador NVIDIA compatibles | NVENC P7/CQ16; cambia automáticamente a x264 si es necesario |
| **Maestro sin pérdida** | Incluye el codificador FFV1 por CPU | MKV muy grande; pensado para archivo o edición |

El bootstrap fija el tiempo de ejecución en **PyTorch 2.13.0+cu130** y TorchVision
0.28.0+cu130, con soporte nativo `sm_120`.
Los usuarios no necesitan instalar el kit de herramientas CUDA, sistema Python, Git, FFmpeg
o modificar `PATH`. Necesitan un controlador de visualización NVIDIA actual para los modos
CUDA.
No instale los requisitos del proyecto original de un motor opcional sobre este entorno:
DiffuEraser fija una compilación antigua de Torch que eliminaría la ruta comprobada para la
serie RTX 50.

El tiempo de ejecución privado actualizado utiliza **CPython 3.13.15** y **pip 26.2.1**.
Gradio 6.25.0, FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0 y Requests 2.34.2
reemplazan la pila Web y de ejecución anterior.
Durante una reconstrucción de tiempo de ejecución verificada, el lanzador conserva una
semilla de hash válida de la caché de cargas de Gradio para que la recuperación de lotes interrumpidos
pueda continuar autenticando cargas caché compatibles; no debilita la validación de
contenido de origen.

## Uso portátil en Windows con un clic

### Requisitos

- Windows de 64 bits 10 22H2 o Windows 11
- Acceso a Internet en el primer lanzamiento
- Una carpeta extraída con permiso de escritura
- Un controlador NVIDIA actual para E2FGVI-HQ (y para un rápido procesamiento LaMa/NVENC)

### Primeros pasos

1. Verifique v0.1.1 en la página Releases y descargue el paquete inicial
   `FrameMend-Portable-Windows-CUDA-v0.1.1.zip`
   y su adyacente `.zip.sha256`.
   Esos nombres de archivo no prueban por sí mismas la disponibilidad; confirme el registro de
   versión inmutable y la suma de comprobación antes de usarla.
2. Extraiga el ZIP completo para que la aplicación esté en **`C:\FM`**.
3. Haga doble clic en **`C:\FM\run.bat`**.
4. Deje la ventana de primer lanzamiento abierta mientras se prepara el tiempo de ejecución
   privado.
5. La aplicación se abre en el navegador; seleccione un video o un lote completo en la misma
   cola.

El ZIP contiene una carpeta corta de nivel superior llamada `FM`. No ejecute la aplicación
desde el interior del ZIP.
`C:\FM`, junto con los nombres cortos de la aplicación y su manejo seguro de colisiones,
evita límites conocidos de rutas en componentes de terceros sin exigir que se habiliten las
rutas largas de Windows para todo el sistema.
Las nuevas carpetas automáticas por lotes utilizan `b_YYYYMMDD_HHMMSS_xxxxxx`, y las rutas
de salida y carga generadas respetan un límite de 220 unidades UTF-16 de Windows sin
cambiar el nombre o modificar vídeos de origen.

El pequeño ZIP inicial omite intencionalmente el entorno de ejecución de varios gigabytes y
los pesos del modelo.
En el primer inicio descarga artefactos verificados de **CPython 3.13.15** y **pip 26.2.1**,
los wheels de **PyTorch 2.13.0+cu130** y TorchVision 0.28.0+cu130 bloqueados por hash, y la
compilación fijada de FFmpeg `n8.1.2-34-g9b6c8969e0`.
El detector y los paquetes modelo de limpieza permanecen bajo demanda, se comprueban por
tamaño exacto y SHA-256, y permanecen dentro de la carpeta portátil. NVIDIA VFX también se
omite.
Después de aceptar explícitamente los términos independientes de NVIDIA, seleccionar el
posprocesamiento descarga y verifica el wheel oficial `nvidia-vfx` 0.1.0.1
(aproximadamente **468 MiB** de descarga y **793 MiB** instalado) dentro de `user_data`.
El ZIP público reducido no redistribuye el wheel, las DLL ni los modelos de NVIDIA.
Después de la descarga de una sola vez, la carpeta se puede mover a otra ubicación o unidad
sin instalar el software de todo el sistema.

Todos los archivos mutables permanecen bajo:

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

### Avisos de actualización de la versión portátil

Históricamente, RC.12 fue el primer paquete compatible con el actualizador, por lo que RC.11
y versiones anteriores no podían descubrirlo por sí solas. Esa transición exigía una
instalación manual de RC.12. Es contexto histórico, no la instrucción de instalación actual.
La respuesta predeterminada del aviso de actualización es **No**: no se descarga ningún ZIP
de actualización ni se cambia ningún archivo administrado de la aplicación salvo que el
usuario esté de acuerdo explícitamente.

v0.1.1 es el límite actual de una sola instalación limpia manual.
El verificador RC.12/RC.13 no pudo enumerar correctamente una respuesta de GitHub que
contenía múltiples versiones, y esos paquetes esperaban una carpeta con versiones dentro de
cada ZIP de actualización.
Instale v0.1.1 manualmente en `C:\FM`; v0.1.1 conserva el analizador de versiones corregido y la
raíz de archivo corta permanente utilizada por actualizaciones automáticas posteriores.
No lo extraiga a través de una instalación en ejecución. Mantenga la carpeta antigua hasta
que la nueva instalación se haya iniciado correctamente.
Copie únicamente las salidas terminadas o configuraciones propias que necesite de forma
explícita y deje que los paquetes de modelos se vuelvan a validar o instalar.
No combine `python`, `ffmpeg`, transacciones del actualizador, archivos temporales o de caché ni el
estado de recuperación pendiente de la instalación anterior.

Un ordenador sin conexión, tiempo de espera, límite de API de GitHub, respuesta mal formada,
versión mutable o verificación fallida nunca bloquea el inicio normal; FrameMend registra un
diagnóstico local limitado y abre la versión instalada.
La CLI normal nunca solicita ni instala una actualización de forma implícita.

La aplicación automática se limita a una versión exacta e inmutable de GitHub de
`CodaLilitari/framemend-portable`.
El resumen criptográfico del ZIP seleccionado debe coincidir con los metadatos inmutables del activo de
GitHub, su `UPDATE_MANIFEST.json` debe coincidir con cada archivo de aplicación
administrada, y `launcher.dat` debe enlazar ese manifiesto exacto.
FrameMend prepara y valida la aplicación antes de reemplazar los archivos administrados,
conserva copias de reversión e instala `launcher.dat` al final como marcador de confirmación
antes de reabrir la aplicación.

El actualizador nunca posee ni elimina `user_data/`, `models/`, `python/` o `ffmpeg/`.
Las salidas, cachés, registros, manifiestos de recuperación, marcadores a plazo aceptados,
paquetes de modelos descargados, componentes NVIDIA opcionales y el tiempo de ejecución
privado permanecen en su lugar.
Si una versión no puede demostrarse inmutable y coherente internamente, FrameMend puede
reportarla, pero no la aplicará automáticamente.

Después de que una actualización aceptada de la aplicación reabra FrameMend, una
verificación de contrato solo PowerShell se ejecuta antes de Python privado, PyTorch o CUDA.
Compara el esquema y los requisitos exactos del entorno de la versión, además de las
identidades de Python, pip, PyTorch, TorchVision, FFmpeg y los componentes locales a la aplicación.
Se reutiliza un tiempo de ejecución equivalente.
Primero se reconstruye un entorno obsoleto a partir de las dependencias
hash-locked de la nueva versión, mientras que la última carpeta `python/` se mueve a la
carpeta de reversión `.fmold` fija.
FrameMend conserva exactamente una generación de tiempo de ejecución anterior inmediata; el
nombre fijo de seis caracteres mantiene determinista el presupuesto de ruta verificado en Windows.
Si la configuración se interrumpe después de la promoción, pero antes de que se comprometa
el nuevo marcador de tiempo de ejecución, el próximo lanzamiento restaura la generación
`.fmold` validada.
Así es como una versión posterior puede actualizar PyTorch sin agrupar o sobrescribir
directamente el entorno privado de varios gigabytes en el ZIP de actualización reducido.
Las versiones fijadas de las dependencias del paquete portátil son las autorizadas; las versiones de
dependencia personalizadas son compatibles a través de instalaciones de origen con un
entorno gestionado por separado, no modificando el tiempo de ejecución privado portátil.

### Diagnóstico de fallos

Después del bootstrap y la comprobación previa, cada inicio del servidor de la aplicación escribe una
carpeta de ejecución local bajo `user_data/logs/runs/<run-id>/`.
Contiene `console.log` (copia de la salida de consola), `gpu.csv` (telemetría periódica de la
GPU), `faults.log` (diagnósticos de fallos de Python) y `activity.json` (marcadores de fase
de lote/modelo/vídeo).
`status.running.json` existe mientras la ejecución está activa y normalmente es reemplazada
por `status.completed.json` o `status.failed.json` cuando termina.

Estos archivos permanecen locales y no se cargan. Las carpetas de ejecución permanecen hasta
que las elimine, así que borre manualmente las que ya no necesite de vez en cuando.
Los registros pueden contener nombres de archivos de vídeo y rutas completas del sistema de
archivos; revíselos antes de compartirlos. Un reinicio forzado, reinicio del controlador o
fallo del sistema puede dejar atrás `status.running.json`.
Eso solo significa que la aplicación no registró un cierre correcto, no que haya causado el
fallo.

### Crear el iniciador público o un archivo FullOffline local para desarrollo

El script de compilación para mantenedores crea de forma predeterminada el pequeño iniciador para la
primera ejecución:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

Sólo para el desarrollo local, el modo explícito FullOffline puede preensamblar el tiempo de
ejecución del núcleo, FFmpeg y tres archivos de modelo del núcleo:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

El constructor emite un archivo ZIP64, una suma de comprobación `.sha256`, esquema-6
`PORTABLE_BUILD.json`, un inventario exacto de archivos administrados `UPDATE_MANIFEST.json`
y el marcador de confirmación `launcher.dat` vinculado al manifiesto dentro de `dist/`.
Copia una lista explícita de archivos permitidos de la aplicación en lugar de empaquetar el
entorno existente del mantenedor.
`-AllowDirty` sólo produce una etapa de arranque `-DEVELOPMENT-LOCAL-ONLY`; no emite ZIP,
suma de comprobación, manifiesto de actualización ni `launcher.dat` deliberadamente y no
debe publicarse.

**FullOffline es sólo una herramienta de desarrollo-local.** Los scripts CI y de lanzamiento
no deben subirlo.
El límite de publicación pública previsto para v0.1.1 es el ZIP inicial reducido más su
archivo SHA-256 solamente, hasta que se resuelva el manejo de fuentes correspondientes de
FFmpeg, un SBOM de tiempo de ejecución, derechos de redistribución de Microsoft DLL y cada
entrada de licencia de modelo.

## Modos de limpieza

### LaMa — rápido

En un RTX 5070 Ti el perfil automático utiliza lotes de detección FP16 YOLO de 16 y lotes de
seguridad FP32 LaMa de 8.
LaMa puede funcionar en la CPU, pero el procesamiento de vídeo será sustancialmente más
lento.

### E2FGVI-HQ — Calidad temporal

E2FGVI-HQ procesa marcos ordenados en clips superpuestos para que pueda utilizar el contexto
temporal y reducir el parpadeo de fotograma a fotograma. El perfil RTX 5070 Ti
predeterminado para:

- clips de 24 fotogramas con superposición de 6 fotogramas
- Radio de vecindad de 5 fotogramas y como máximo 3 fotogramas de referencia
- Margen de recorte estable de 128 píxeles
- Relleno de máscaras de 4 píxeles más el preset de cobertura seleccionado
- Límite de 1.25 millones de píxeles para el recorte con relleno
- Inferencia BF16 con una pequeña sección de convolución deformable en FP32

El proyecto original E2FGVI-HQ y su checkpoint se tratan como **CC BY-NC 4.0** y
son para uso no comercial a menos que se obtenga un permiso separado.
La adaptación activa FrameMend también contiene una fuente derivada de FuseFormer cuya
revisión comparada no publica licencia.
El componente combinado E2FGVI-HQ es por lo tanto `unverified` y requiere el reconocimiento
de licencia sin resolver, así como la aceptación no comercial; el reconocimiento no es
permiso.

Todos los modos temporales ahora detienen sus ventanas de referencia en los cortes de escena
bruscos detectados y los límites de la trayectoria de la marca de agua.
Esto evita introducir tomas no relacionadas o una marca de agua de otra esquina en una
ventana de inferencia temporal, una causa común de desgarros y
reconstrucción fantasmal.

### ProPainter — opcional de alta calidad

ProPainter utiliza la pintura de vídeo basada en la propagación y el transformador para
casos de movimiento y textura más difíciles.
Su paquete verificado bajo demanda es aproximadamente **0.19 GiB** y no está incluido en el
ZIP de arranque. Revise y acepte las condiciones no comerciales de licencia S-Lab 1.0 antes
de instalarlo:

```powershell
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — experimental

DiffuEraser añade refinamiento por difusión después de un resultado previo de
ProPainter.
Su propio paquete verificado añade aproximadamente **8.86 GiB**; con la dependencia
ProPainter, la descarga opcional es aproximadamente **9.05 GiB** total.
El adaptador portátil utiliza SDPA nativo de PyTorch, recortes acotados a resolución nativa y
descarga de CPU a nivel de bloque para que una GPU de 16 GB tenga un camino factible, pero
la descarga lo hace extremadamente lento.

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

**Estado de validación:** Los manifiestos del modelo, las descargas reanudables, el
aislamiento de la dependencia, las importaciones de adaptadores, los límites del clip y el
la conexión de la descarga a CPU tienen cobertura automatizada.
Bajo Diffusers 0.40.0, una inferencia de CUDA sintética limitada pasó sobre un RTX 5070 Ti
en el recorte mínimo admitido por el motor por encima de 256 píxeles: 22 cuadros a 264×264 con
PCM de dos pasos.
La carga del modelo tomó 24.643 segundos y la inferencia tomó 19.186 segundos.
Los píxeles fuera de la máscara coincidieron exactamente; la asignación/reserva máxima de
PyTorch fue **5,716,349,440/5,989,466,112 bytes**, y ambos contadores regresaron a
33,554,432 bytes después del desmontaje.
El uso total informado por el controlador fue de 5.093 MiB antes y de 4.969 MiB después de la
sonda.
Fue una sonda sintética que cumplía el mínimo; no es una validación representativa de la
calidad visual, la duración ni la estabilidad con video real.
DiffuEraser sigue siendo experimental y extremadamente lento; utilice E2FGVI-HQ o ProPainter
para un trabajo confiable.

### Unblend — recuperación precisa bajo su propia marca

Unblend no repinta la zona marcada. Resta la marca translúcida, repara lo que el
codificador de video cambió en sus bordes y nunca modifica píxeles fuera de ella.
Funciona solo con la marca de una cuenta y necesita el perfil privado y medido de esa
marca en `models/unblend`; FrameMend no incluye ni descarga ninguno. Sin un perfil, la
interfaz web no muestra el motor.

Unblend lee primero el nombre de la cuenta en la marca. Los clips con la marca de otra
cuenta se rechazan y quedan intactos, y los clips sin marca pasan sin recodificarse.
Acepta archivos originales de 1280×704 y 704×1280 a 30 fps, de hasta unos 15 segundos.
No carga el detector ni paquetes de modelos, por lo que no exige confirmar licencias; la
cobertura de máscara no le afecta.

En una prueba medida con la imagen real conocida (1,184 cuadros), la precisión en los
píxeles de la marca fue de 44.1 dB PSNR, frente a 24.8 dB con ProPainter y 24.2 dB con
DiffuEraser. Es un resultado para la marca de una cuenta, no una comparativa general.

## Cobertura de máscaras y estabilización temporal

La interfaz Web ofrece una opción de **Cobertura de máscara** para cada motor de
limpieza:

- **Conservadora** estabiliza las detecciones verificadas sin relleno adicional
  preestablecido. Conserva la mayor cantidad de imágenes de origen, pero puede dejar bordes
  débiles de marcas de agua.
- **Estándar** es la configuración predeterminada y recomendada. Aplica un suavizado robusto
  de la caja local de escena, recupera sólo cortos huecos de detección soportados y añade un
  margen moderado adaptado a la resolución.
- **Más amplia** usa una ventana temporal mayor, salva huecos compatibles algo más largos y
  expande más la máscara para nombres de usuario persistentes o bordes translúcidos. Pide al
  limpiador reconstruir una zona mayor de imagen auténtica.

Cada ajuste evita que una detección aislada inicie una pista para toda la toma, se detiene en
cortes de escena duros y saltos de ubicación de marcas de agua, y se niega a llenar largos
huecos no soportados.
Más ancha no mejora la memoria de YOLO; cambia la recuperación temporal limitada y expande
las máscaras alrededor de las detecciones retenidas.

## Limpieza y ampliación opcionales con NVIDIA (RC.9)

RC.9 separa NVIDIA Denoise, Deblur y el aumento de escala en controles independientes. Se
ejecuta dentro de esta aplicación portátil PyTorch/Gradio; **ComfyUI no es necesario**.
Cada etapa de NVIDIA requiere Windows de 64 bits, el tiempo de ejecución CPython 3.13.15,
una GPU NVIDIA GeForce RTX con soporte CUDA en funcionamiento y un controlador NVIDIA actual
compatible.
Los controladores Studio o Game Ready pueden funcionar; Studio es la recomendación
conservadora para largas cargas de trabajo del creador, pero la rama del controlador por sí
sola no es una garantía de estabilidad.

- **Denoise:** Desactivado por defecto. Cuando se activa, tiene su propio nivel Bajo
  (predeterminado), Medio, Alto o Ultra.
- **Deblur:** Desactivado de forma independiente por defecto, con su propio nivel Bajo
  (predeterminado), Medio, Alto o Ultra.
- Ambos efectos de limpieza se pueden activar juntos. La interfaz de usuario muestra una
  advertencia avanzada sobre pérdida de textura, halos, artefactos de anillo y sobreprocesamiento.
- **Upscale:** Deshabilitado por defecto.
- **Objetivo:** UHD por defecto, con opciones FHD, QHD, UHD y 1.5x/2x/3x/4x que conservan la
  relación de aspecto. La fuente nunca se deforma ni se reduce para cumplir un objetivo.
- **Modelo de ampliación:** **Standard High** por defecto; también están disponibles los modos
  estándar Ultra, Clean-source High y Clean-source Ultra. Los modos estándar se adaptan al
  video comprimido típico; los modos de fuente limpia están diseñados para entradas ya
  limpias y de alta tasa de bits.
- **Codec:** Auto por defecto. Auto selecciona H.264 cuando ambas dimensiones de salida son
  como máximo 4096 píxeles y HEVC cuando cualquiera de las dos dimensiones es superior a
  4096. La selección explícita de H.264 por encima de ese límite se rechaza con indicaciones;
  también se rechaza cualquier dimensión superior a 8192.

El control de términos NVIDIA aparece cada vez que se selecciona la limpieza o el aumento de
escala.
El primer uso requiere la aceptación explícita del [Acuerdo de licencia de software NVIDIA](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[Condiciones del producto AI](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)
y [Licencia de modelo abierta](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).
La aplicación descarga y verifica el wheel oficial fijado [`nvidia-vfx` 0.1.0.1](https://pypi.org/project/nvidia-vfx/).
Su descarga de aproximadamente 468 MiB se expande a aproximadamente 793 MiB bajo
`user_data`; el ZIP público reducido no redistribuye el wheel, las DLL ni los modelos de NVIDIA.

Las opciones de procesamiento y los nombres de salida son:

| Procesamiento | Salida |
| --- | --- |
| Únicamente eliminación de las marcas de agua | `*_clean` |
| Denoise directo / Deblur | `*_dn` / `*_db` |
| Denoise directo + Deblur | `*_dn_db` |
| Ampliación directa | `*_up` |
| Limpieza directa + ampliación | `*_dn_up` / `*_db_up` |
| Denoise directo + Deblur + ampliación | `*_dn_db_up` |
| Marca de agua + limpieza | `*_clean_dn` / `*_clean_db` |
| Marca de agua + Denoise + Deblur | `*_clean_dn_db` |
| Marca de agua + ampliación | `*_clean_up` |
| Marca de agua + una limpieza + ampliación | `*_clean_dn_up` / `*_clean_db_up` |
| Marca de agua + ambas limpiezas + ampliación | `*_clean_dn_db_up` |

Los tokens sufijos compactos son `_clean` (eliminación de marcas de agua), `_dn` (Denoise),
`_db` (Deblur) y `_up` (Upscale), siempre en orden de procesamiento.
Los manifiestos de recuperación existentes continúan utilizando sus nombres de archivo
heredados registrados exactamente.

La eliminación de la marca de agua puede desactivarse para ejecutar solo Denoise, solo
Deblur, ambas limpiezas, solo ampliación o cualquier cadena compatible de limpieza y ampliación.
La aplicación sólo rechaza un lote en el que la eliminación de marcas de agua, tanto los
efectos de limpieza como el aumento de escala están desactivados. Los originales nunca se
modifican.

Cuando se activa la eliminación de marcas de agua, todos los vídeos se limpian
secuencialmente. Por defecto, cada maestro `*_clean` nativo se publica primero.
Desmarque **Mantener maestro sin marca de agua** para omitir ese archivo generado
solo después de que se valide el resultado derivado de NVIDIA y una nueva validación sólida
confirme que el archivo `_clean` generado sigue sin cambios. FrameMend nunca elimina un
archivo que el usuario haya sustituido o editado.
El detector y limpiador se liberan completamente antes de que comience un trabajador NVIDIA
aislado. Para cada cuadro, el trabajador ejecuta estrictamente:

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

Denoise → Deblur → Upscale es una inferencia de ingeniería FrameMend.
NVIDIA documenta Denoise y Deblur como operaciones de la misma resolución e identifica
Deblur como útil antes de la súper resolución, pero no prescribe el orden de los dos efectos
de limpieza.
Aplicar Deblur a material ruidoso puede amplificar artefactos; inspeccione cuidadosamente un
resultado de dos limpiezas.

La limpieza precede al aumento de escala, pero ningún intermediario de limpieza NVIDIA solo
se guarda cuando el aumento de escala lo sigue. El maestro nativo `*_clean` se mantiene por
defecto.
Si se desmarca la opción de conservación, FrameMend elimina solo ese archivo generado después
de validar el resultado derivado de NVIDIA y de confirmar mediante una nueva validación sólida
que el archivo `_clean` generado no ha cambiado. Nunca elimina un archivo que el usuario haya
sustituido o editado. Ante un fallo, una cancelación o un error fatal durante la configuración
de NVIDIA, muestra el maestro limpio validado conservado como alternativa y lo mantiene
recuperable.
Con la eliminación de la marca de agua inhabilitada, el trabajador recibe directamente la
fuente intacta.

La salida H.264 utiliza NVENC cuando la comprobación previa tiene éxito; HEVC utiliza el codificador
HEVC NVENC y el etiquetado `hvc1` para la compatibilidad MP4.
Si falla la comprobación previa de NVENC, la consola y los registros informan claramente el uso
alternativo de x264 o x265 por software. Los derivados de NVIDIA siguen siendo **con pérdidas**
incluso cuando el contenedor es MKV.
Se conservan audio, metadatos, capítulos y secuencias auxiliares compatibles cuando el
contenedor de salida lo permite.

Video Super Resolution puede reconstruir detalles finos plausibles; no puede recuperar
información que nunca estuvo presente en la fuente.
La API de Python de NVIDIA se aplica por fotograma, por lo que esta integración no afirma tener
conciencia temporal.
Mantenga el original y, cuando la eliminación de la marca de agua está activada, el maestro
nativo `*_clean` como fuentes de archivo/edición.
Inspeccione los derivados para caras, texto, líneas delgadas, movimiento rápido,
suavizado excesivo y artefactos de anillo. La ampliación mejora la presentación, no la precisión de eliminación
de marcas de agua.

La ruta inicial de NVIDIA admite entradas SDR de 8 bits, con velocidad de fotogramas constante,
sin rotación y con píxeles cuadrados.
Las fuentes HDR o de 10 bits, con velocidad de fotogramas variable, rotadas y anamórficas se omiten en lugar de
convertir silenciosamente o deformar.
Para entradas aceptadas, el pipeline RGB utiliza un rango de color y una matriz de conversión
explícitos con conocimiento de la fuente en lugar de los valores predeterminados implícitos
de FFmpeg.
Consulte la [API de Python de NVIDIA](https://docs.nvidia.com/maxine/vfx-python/latest/api.html) y la documentación de [Video Super Resolution](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html) para conocer las
restricciones subyacentes de API y filtros.

La implementación anterior de dos efectos de limpieza más ampliación superó su prueba acotada de RC.8
el 2026-08-03 en un RTX 5070 Ti.
La nueva cadena de tres efectos de RC.9, Denoise → Deblur → Upscale, superó por separado su
[matriz RTX 5070 Ti limitada](docs/validation/rc9-rtx-5070-ti.md) en la misma fecha: tres
tres ejecuciones consecutivas de la cadena completa, modos de solo limpieza, HEVC por encima de
4096, cancelación y recuperación, comprobaciones de audio y cadencia, salida del trabajador y
retorno de VRAM se completaron sin OOM ni reinicio del controlador.
La inspección visual sintética encontró un alisado visible del borde y un suave halo/anillo
después de la cadena completa, por lo que la trayectoria combinada sigue siendo una opción
avanzada, dependiente de la fuente en lugar de una recomendación de calidad universal.

## Calidad de salida y preservación de la fuente

La interfaz Web usa de forma predeterminada **Alta calidad — recomendado**. En los sistemas
CUDA esto utiliza NVENC P7, CQ16, análisis multipass de resolución completa y ningún límite
de tasa de bits derivado de la fuente.
Todavía es H.264 y por lo tanto todavía con pérdidas, pero no se aplica ningún
redimensionamiento ni escalado durante la codificación de eliminación de marcas de agua.
La limpieza/ampliación NVIDIA opcional usa su propia y única codificación final. El perfil
equilibrado de eliminación de marcas de agua conserva el comportamiento P6/CQ18 más
pequeño/rápido.

**Maestro sin pérdida** almacena los fotogramas BGR limpios como FFV1 nivel 3 en MKV.
No introduce otra generación de vídeo con pérdidas, pero los archivos son muy grandes y el
soporte de reproducción nativo de Windows/browser es limitado; se recomienda VLC, mpv,
FFmpeg o un editor con capacidad para FFV1.

Cuando el detector no encuentra ninguna marca de agua en ningún marco decodificado, una
salida normal se copia byte-por-byte a su nombre `_clean` del mismo contenedor en lugar de
ser decodificado y codificado de nuevo.
Si se seleccionó el maestro MKV sin pérdida, los flujos originales se remultiplexan sin pérdida en
MKV sin volver a codificar.
Para los vídeos editados, el audio fuente compatible se copia en secuencia sin volver a
codificar; la conversión AAC se utiliza sólo cuando el contenedor de salida no puede aceptar
el códec de audio original.

## Procesamiento de vídeo por lotes

Use **Examinar y agregar videos** para abrir el selector de varios archivos de Windows.
Mantenga pulsada Ctrl o Shift para seleccionar varios archivos, haga clic en el botón de
nuevo para añadir otra selección o arrastre varios archivos MP4, MOV, AVI o MKV a la lista.
Deje **Eliminar marcas de agua** activado para limpiar el lote, o desactívelo para la
limpieza directa de NVIDIA, el aumento de escala, o ambos. A continuación, haga clic en
**Procesar vídeos seleccionados** una vez.

La carpeta permanente se muestra en la interfaz de usuario web. Los lotes portátiles se
almacenan en:

```text
<portable-folder>\user_data\gradio_outputs\
b_YYYYMMDD_HHMMSS_xxxxxx\
```

Una interfaz de usuario Web de origen predeterminada a
`<repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\`, o a la misma ruta debajo de
`FRAMEMEND_DATA_DIR` cuando se establece esa variable.
El CLI soportado por defecto a `user_data\cli_outputs\b_<timestamp>_<id>\`; `--output-dir`
selecciona un directorio por lotes y `--output` requiere exactamente una entrada resuelta.

Cuando se activa la eliminación, los vídeos se ejecutan secuencialmente para mantener la
memoria GPU estable mientras el detector y el limpiador seleccionado permanecen cargados
para la fase de limpieza.
En modo NVIDIA directo, ninguno se carga: las entradas originales se entregan a un
trabajador NVIDIA aislado, que carga el efecto o efectos seleccionados una vez para la cola
y sale después.
Tan pronto como un vídeo termina, aparece en la lista de archivos completados y permanece en
la carpeta de salida mostrada.
Las salidas limpias normales retienen el sufijo del contenedor fuente, como `name_clean.mp4`
o `name_clean.mov`; los maestros sin pérdidas utilizan `name_clean.mkv`.
Los sufijos numéricos se añaden sólo para colisiones. La interfaz de usuario web ya no
espera ni crea un ZIP de resultados combinados.

Cuando la eliminación de marcas de agua y cualquiera de las etapas NVIDIA están habilitadas,
la aplicación crea las salidas nativas limpias, descarga el removedor y luego procesa todos
los elementos exitosos en una fase NVIDIA.
Conserva esos maestros por defecto; desmarque la casilla de conservación para mantener solo los
derivados NVIDIA validados, una vez que una nueva validación sólida también confirme que el
archivo `_clean` generado no ha cambiado. El sufijo exacto sigue la tabla anterior.
No se guarda ningún intermediario NVIDIA de limpieza solo.

Cuando la eliminación de la marca de agua está deshabilitada, las entradas originales van
directamente a la etapa o etapas NVIDIA seleccionadas.
No hay `name_clean.*` intermedio, y cada original permanece intacto.

Use **Detener lote actual** para solicitar la cancelación sin esperar al resto de la
cola de GPU.
Durante el procesamiento de NVIDIA, el supervisor comprueba que la señal y termina el árbol
de proceso del trabajador de forma segura; todas las salidas completadas, los maestros
nativos limpios y las entradas originales permanecen disponibles.
Una cancelación o un error fatal durante la configuración de NVIDIA muestra de forma
consistente los maestros limpios validados conservados como alternativas y los mantiene
recuperables.
Si una descarga limpia o verificada se está ejecutando actualmente, se detiene
cooperativamente en el siguiente punto seguro.

### Recuperación interrumpida por lotes

El pipeline compartido de la interfaz Web y la CLI escribe de forma atómica un
`batch_state.json` de esquema 3 después de la configuración y de cada elemento o etapa validada.
Registra los ajustes exactos, las huellas dactilares de origen, los resultados previstos,
las validaciones terminadas, los fallos, la cancelación y el trabajo pendiente.
En un inicio posterior, aparece un panel localizado **Recuperar lote interrumpido**
sólo cuando existe un manifiesto recuperable.

La recuperación siempre es manual. **Reanudar** restaura la configuración exacta guardada,
revalida las salidas existentes, conserva los archivos válidos completados y sólo reinicia
el trabajo pendiente o interrumpido.
**Descartar** marca el lote como abandonado sin eliminar fuentes, salidas, registros ni el
manifiesto. Un elemento posterior fallido nunca elimina un resultado validado anteriormente.
Los nuevos manifiestos persisten una identidad SHA-256 fuerte para cada fuente. Una
reescritura de sólo marca de tiempo se acepta sólo cuando los bytes todavía coinciden con
esa identidad.
La ruta de compatibilidad web heredada de RC.11 se limita a una caché de carga configurada
destinada al contenido de Gradio y verifica su resumen criptográfico guardado; las rutas arbitrarias y los
cambios de ruta, tamaño o contenido permanecen rechazados.
Los manifiestos recuperables de esquema 1 y 2 siguen siendo cargables y se actualizan
atómicamente al esquema 3 en la siguiente escritura. Los usuarios de CLI ejecutan
`framemend recover`.

Mientras se ejecuta la recuperación, Reanudar, Desactivar y el selector están desactivados y
un bloqueo de ejecución única del lado del servidor rechaza duplicados.
En el área de estado se muestran los detalles de validación y fallo limitado.
Sólo los archivos recién completados por el intento actual se publican en la interfaz de
usuario de la Web; las salidas validadas más antiguas permanecen en su carpeta mostrada sin
ser reajustadas.

Las carpetas por lotes predeterminadas/Web mantienen `batch_state.json` junto a sus medios.
Los destinos CLI `--output-dir` o `--output` reutilizados mantienen registros de
recuperación sin colisiones bajo `.fm-b\<batch-id>.json`; use
`framemend recover --root <output-folder>` para enumerarlos.
Los registros Legacy `processed_*\batch_state.json` y
`.framemend-batches\<batch-id>\batch_state.json` permanecen legibles en su lugar; la
recuperación nunca renombra sus salidas validadas.

## Línea de comandos compatible y pipeline de Python

Los usuarios portátiles ejecutan **`framemend-cli.bat`**. Los usuarios de origen o de
paquete instalado ejecutan `framemend` o `python -m framemend`. Los comandos soportados son:

- `framemend process`
- `framemend recover`
- `framemend doctor`
- `framemend models status|install`
- `framemend licenses [--json]`
- `framemend web [--open-browser]`

`process` acepta varios archivos o directorios, examina los directorios sin recursión a
menos que se suministre `--recursive`, y soporta la eliminación de marcas de agua, ya sea
efectos de limpieza, la ampliación y todas las cadenas compatibles.
El CLI nunca acepta términos de componente implícitamente. Vea la [referencia CLI completa](docs/cli-reference.md) para banderas, reglas de salida, ejemplos, recuperación y códigos de
salida.

La interfaz de usuario Web, CLI y la API por lotes de Python soportadas son adaptadores a
través de `framemend.pipeline`.
RC.9 hace una ruptura limpia del espacio de nombres: no hay importación de compatibilidad
`sorawm`, alias `SoraWM` ni alternativa para variables de entorno `SORAWM_*`.
Los datos de lotes recuperables existentes se migran para la conservación de datos, no para
la compatibilidad con API. Vea la [guía del desarrollador](docs/developer-guide.md).

## Idiomas de la interfaz Web

El selector en la parte superior de la página local proporciona:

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

Estos son los catorce idiomas seleccionables en la aplicación.
Inglés sigue siendo el predeterminado; Simplified y tradicional chino son seleccionables
independientemente en lugar de ser inferido del navegador o el sistema operativo locale.

La [página de lanzamiento de Sora 2](https://openai.com/index/sora-2/) de OpenAI documenta
el despliegue inicial en Estados Unidos y Canadá, pero no publica cifras de popularidad por
país. Un [informe contemporáneo de TechCrunch](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
documentó que el lanzamiento histórico para Android abarcó Estados Unidos, Canadá, Japón,
Corea del Sur, Taiwán, Tailandia y Vietnam. OpenAI también publicó información localizada
sobre Sora 2 en
[japonés](https://openai.com/ja-JP/index/sora-2/),
[coreano](https://openai.com/ko-KR/index/sora-2/),
[español latinoamericano](https://openai.com/es-419/index/sora-2/),
[portugués de Brasil](https://openai.com/pt-BR/index/sora-2/),
[francés](https://openai.com/fr-FR/index/sora-2/),
[tailandés](https://openai.com/th-TH/index/sora-2/) y
[vietnamita](https://openai.com/vi-VN/index/sora-2/). Este conjunto de idiomas ofrece
cobertura de mercados de lanzamiento y de un público más amplio; no es una clasificación
verificada de popularidad ni prueba de respaldo o despliegue en un país concreto. Esas
páginas localizadas de OpenAI indican ahora que la experiencia Sora original dejó de estar
disponible el 26 de abril de 2026, por lo que no demuestran la disponibilidad actual del producto.

La localización Choctaw utiliza la ortografía contemporánea de la Nación Choctaw donde se
dispone de un equivalente documentado y conserva términos técnicos ingleses claros donde no
se pudo verificar ningún término de software estandarizado.
Se acoge con satisfacción la revisión comunitaria.

## Instalación desde el código fuente

El lanzador portátil anterior se recomienda para los usuarios de Windows. Los
desarrolladores pueden instalar desde el origen con [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

La línea base de origen reproducible es CPython 3.13.15. En los sistemas compatibles con
Windows/Linux x86-64, este proyecto selecciona PyTorch 2.13.0 con CUDA 13.0.
FFmpeg debe instalarse o colocarse en `ffmpeg/` para un entorno de fuente manual.

Ejecute el comando Web soportado sin abrir un navegador:

```bash
python -m framemend web
```

Añadir `--open-browser` sólo cuando se desee. `run.bat` portátil sigue siendo el lanzador
orientado al navegador.

Uso de lotes de Python soportado:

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

## Opciones avanzadas

Los valores predeterminados portátiles son apropiados para un RTX 5070 Ti. Las variables de
entorno opcionales incluyen:

- `FRAMEMEND_DETECTION_BATCH_SIZE`
- `FRAMEMEND_INPAINT_BATCH_SIZE`
- `FRAMEMEND_UNBLEND_BATCH_SIZE`
- `FRAMEMEND_USE_NVENC=0` para forzar el software x264
- `FRAMEMEND_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `FRAMEMEND_MASK_COVERAGE=conservative|standard|wider`
- `FRAMEMEND_NVENC_PRESET`, `FRAMEMEND_NVENC_CQ` y `FRAMEMEND_NVENC_MULTIPASS`
- `FRAMEMEND_GRADIO_PORT` para solicitar un puerto local fijo
- `FRAMEMEND_E2FGVI_CLIP_LENGTH`
- `FRAMEMEND_E2FGVI_OVERLAP`
- `FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE`
- `FRAMEMEND_E2FGVI_MAX_REFS`
- `FRAMEMEND_E2FGVI_ROI_MARGIN`
- `FRAMEMEND_E2FGVI_MASK_PADDING`
- `FRAMEMEND_E2FGVI_MAX_ROI_PIXELS`
- `FRAMEMEND_E2FGVI_BF16`
- `FRAMEMEND_E2FGVI_COMPILE`

## Conjunto de datos

El autor original publicó el conjunto de datos del detector etiquetado en [Hugging Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset).

## Licencia y avisos

> **Auditoría de cumplimiento técnico, no asesoramiento legal.** Las entradas no resueltas
> permanecen sin resolver; FrameMend Portable v0.1.1 no está representado como totalmente
> autorizado.
> Aceptar términos o reconocer una advertencia no otorga permiso y no reemplaza una revisión
> de derechos para el uso y redistribución previstos.

FrameMend Portable sigue siendo un fork Apache-2.0 de SoraWatermarkCleaner por linkedlist771.
Se conserva el archivo raíz [LICENSE](LICENSE).
FrameMend Portable es independiente y no está afiliado ni respaldado por linkedlist771,
OpenAI o NVIDIA.
Los componentes opcionales/de tiempo de ejecución conservan sus propias licencias y su
estatus no resuelto:

- Ultralytics sigue distribuyéndose temporalmente bajo AGPL-3.0, con el texto
  completo de AGPL y la ubicación de origen incluidos. Los derechos de peso del detector
  permanecen sin resolver; la postura de distribución de AGPL no los resuelve.
- La adaptación E2FGVI de FrameMend incluye una fuente derivada de FuseFormer cuya revisión
  comparada no publica ninguna licencia; la asignación de fuentes de ProPainter/RAFT y
  DiffuEraser modificado tampoco está completamente trazada. Estos componentes siguen
  siendo `unverified`. Los componentes de Stable Diffusion tienen sus propios términos
  OpenRAIL, y NVIDIA VFX requiere términos NVIDIA separados.
- Los códigos LaMa/Big-LaMa y SpyNet/OpenMMLab y la procedencia del peso se registran por
  separado. Una licencia de código no es automáticamente una licencia para pesos de modelos;
  las entradas siguen siendo `unverified` donde los derechos de peso no se establecen de
  forma independiente.
- El repositorio de peso PCM fijado no declara ninguna licencia. Su estado no está resuelto,
  no Apache-2.0.
- La construcción portátil de FFmpeg es GPL. FullOffline sigue siendo herramienta de
  desarrollo local y no es un activo de liberación pública.

Revise el alcance de licencias y fuentes en [LICENSE_SCOPE.md](LICENSE_SCOPE.md), el archivo
completo [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), el manifiesto legible por máquina
[THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json) y la [auditoría técnica de licencias
de v0.1.0](docs/license-audit/windows-cuda-v0.1.0.md) fechada antes de su uso,
redistribución o despliegue comercial.

## Cómo citar

Por favor, conserve la citación del proyecto original:

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## Agradecimientos

- **linkedlist771** para el proyecto y detector SoraWatermarkCleaner original
- **Andrei Pemberton** ([@andreipemberton](https://github.com/andreipemberton)) y
  **Coda Lilitari** (colaboradora de programación con IA) por el
  entorno de ejecución portátil para Windows de este fork, optimización de la serie
  CUDA/RTX 50, cola por lotes con publicación progresiva, catorce idiomas de interfaz Web
  seleccionables, integración de cuatro motores, seguridad temporal de escena/pista,
  paquetes de modelos verificados opcionales, limpieza/upscaling secuencial de NVIDIA VFX,
  recuperación interrumpida por lotes, perfiles de salida de mantenimiento de fuentes, ruta
  NVENC y mejoras de fiabilidad
- [IOPAint](https://github.com/Sanster/IOPaint) para la integración de LaMa en la que se
  basa la ruta focalizada de ejecución
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) para la arquitectura de pintura temporal
- [ProPainter](https://github.com/sczhou/ProPainter) y
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser) por sus arquitecturas
  opcionales de pintura de vídeo
- [NVIDIA Video
  Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html) para
  el entorno opcional de Video Super Resolution con licencia independiente. Este
  proyecto no está avalado por NVIDIA ni está afiliado a NVIDIA.
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) para la detección de
  objetos
