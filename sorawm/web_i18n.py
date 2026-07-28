"""Translations used by the local Gradio interface.

English is deliberately the default.  Model names, filenames, CUDA, NVENC,
and other technical identifiers stay unchanged across locales.
"""

from __future__ import annotations

from typing import Any

DEFAULT_LANGUAGE = "en"

LANGUAGE_CHOICES = [
    ("English", "en"),
    ("Русский", "ru"),
    ("Українська", "uk"),
    ("Deutsch", "de"),
    ("Chahta Anumpa", "cho"),
]


ENGLISH = {
    "language_label": "Language",
    "header": (
        "# 🎬 Sora Watermark Cleaner\n"
        "### Remove watermarks from one video or a whole batch\n\n"
        "Choose one or more videos. Each finished result appears immediately "
        "and is saved to the listed output folder as "
        "`<original-name>_clean` with its source container, or as MKV for a "
        "lossless master."
    ),
    "runtime": (
        "**Acceleration:** {device} | YOLO {detector_precision} batch "
        "{detector_batch} | Selected backend: {backend} | {encoder}"
    ),
    "backend_lama_ready": "LaMa FP32 batch {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQ unavailable (CUDA required)",
    "backend_propainter_ready": (
        "ProPainter available (CUDA; model downloads on demand)"
    ),
    "backend_propainter_unavailable": (
        "ProPainter unavailable (CUDA required)"
    ),
    "backend_diffueraser_ready": (
        "DiffuEraser available (experimental; on-demand; very slow)"
    ),
    "backend_diffueraser_unavailable": (
        "DiffuEraser unavailable (CUDA required)"
    ),
    "cuda_required_error": (
        "{backend} requires an NVIDIA GPU with CUDA. "
        "Select LaMa to use the slower CPU fallback."
    ),
    "cleaning_mode_label": "Cleaning mode",
    "cleaning_mode_info": (
        "LaMa is fastest and has a slower CPU fallback. E2FGVI-HQ requires "
        "an NVIDIA CUDA GPU and uses neighboring frames to reduce flicker. "
        "ProPainter is the high-quality temporal option. DiffuEraser is "
        "experimental and very slow. Their large models download on demand. "
        "E2FGVI-HQ, ProPainter, and DiffuEraser's ProPainter prior are for "
        "non-commercial use only."
    ),
    "mode_lama": "Fast — LaMa",
    "mode_e2fgvi": "Temporal Quality — E2FGVI-HQ (CUDA required, slower)",
    "mode_propainter": (
        "High Quality — ProPainter (CUDA; on-demand model)"
    ),
    "mode_diffueraser": (
        "Experimental — DiffuEraser (CUDA; on-demand; very slow)"
    ),
    "encoder_lossless": "FFV1 lossless master (CPU)",
    "output_quality_label": "Output quality",
    "output_quality_info": (
        "High quality is the default. Videos with no detected watermark are "
        "preserved without re-encoding. Lossless master stores edited frames "
        "as FFV1/MKV and can be extremely large. No profile upscales."
    ),
    "quality_balanced": "Balanced — smaller and faster (lossy)",
    "quality_source_faithful": "High quality — recommended (still lossy)",
    "quality_lossless_master": "Lossless master — FFV1/MKV (very large)",
    "select_heading": "### 📤 Select videos",
    "select_help": (
        "Use **Browse and add videos** to open the Windows multi-file picker "
        "(Ctrl/Shift selects several files), click it again to add more, or "
        "drag several videos into the list."
    ),
    "browse_button": "📁 Browse and add videos",
    "selected_videos_label": "Selected videos",
    "process_button": "🚀 Clean selected videos",
    "status_label": "Processing status",
    "output_folder_label": "Output folder",
    "completed_outputs_label": "Completed videos — available immediately",
    "instructions": (
        "---\n"
        "### 📝 How it works\n"
        "1. Select one or many MP4, MOV, AVI, or MKV videos\n"
        "2. Choose LaMa, E2FGVI-HQ, ProPainter, or experimental DiffuEraser\n"
        "3. Choose balanced, high-quality, or lossless-master output\n"
        "4. Start the queue once; videos run one at a time for stable GPU use\n"
        "5. Each completed `*_clean` video appears immediately and remains in "
        "the listed output folder\n\n"
        "**No ZIP step:** results stay as individual video files."
    ),
    "footer": (
        "---\n"
        "Original project by "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "Portable CUDA, batch, localization, and E2FGVI-HQ enhancements by "
        "**Lilitari** · "
        "[This fork](https://github.com/andreipemberton/SoraWatermarkCleaner)"
    ),
    "phase_detect": "🔍 Detecting watermarks",
    "phase_remove": "🧹 Removing watermarks",
    "phase_audio": "🎵 Preserving audio and metadata",
    "progress_start": "🚀 Starting video {index}/{total}: {name}",
    "progress_complete": "✅ Queue complete",
    "no_videos": "⚠️ Select one or more videos first.",
    "queue_start_failed": "❌ Could not start the processing queue: {error}",
    "queue_ready": (
        "⏳ Queued {total} video(s). Completed files will appear below one "
        "by one.\n📂 Output folder: {folder}"
    ),
    "item_complete": (
        "✅ Finished {index}/{total}: {output}\nCompleted {completed}; failed {failed}."
    ),
    "item_audio_warning": (
        "⚠️ Finished {index}/{total}: {output} (video is clean, but audio "
        "merge failed).\nCompleted {completed}; failed {failed}."
    ),
    "item_failed": (
        "❌ Failed {index}/{total}: {name}: {error}\n"
        "Completed {completed}; failed {failed}. Continuing with the queue."
    ),
    "batch_summary": "✅ Completed {completed} of {total} video(s).",
    "batch_failures": "❌ Failed {count}: {details}",
    "batch_warnings": "⚠️ Warnings: {details}",
    "audio_warning_detail": "{name}: audio merge failed",
    "single_missing": "⚠️ Select a video first.",
    "single_success": "✅ Saved: {output}",
    "single_audio_warning": (
        "⚠️ The watermark was removed, but the audio merge failed. "
        "The clean video-only result is available as {output}."
    ),
    "single_failed": "❌ Error processing video: {error}",
}


RUSSIAN = {
    "language_label": "Язык",
    "header": (
        "# 🎬 Sora Watermark Cleaner\n"
        "### Удаление водяных знаков из одного видео или целой партии\n\n"
        "Выберите одно или несколько видео. Каждый готовый результат появится "
        "сразу и будет сохранён в указанной папке под именем "
        "`<исходное-имя>_clean` в исходном контейнере или как MKV для "
        "мастер-копии без потерь."
    ),
    "runtime": (
        "**Ускорение:** {device} | YOLO {detector_precision}, пакет "
        "{detector_batch} | Выбранный модуль: {backend} | {encoder}"
    ),
    "backend_lama_ready": "LaMa FP32, пакет {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQ недоступен (требуется CUDA)",
    "backend_propainter_ready": (
        "ProPainter доступен (CUDA; модель загружается по требованию)"
    ),
    "backend_propainter_unavailable": (
        "ProPainter недоступен (требуется CUDA)"
    ),
    "backend_diffueraser_ready": (
        "DiffuEraser доступен (экспериментально; по требованию; очень медленно)"
    ),
    "backend_diffueraser_unavailable": (
        "DiffuEraser недоступен (требуется CUDA)"
    ),
    "cuda_required_error": (
        "Для {backend} нужна видеокарта NVIDIA с CUDA. "
        "Выберите LaMa для более медленной работы на CPU."
    ),
    "cleaning_mode_label": "Режим очистки",
    "cleaning_mode_info": (
        "LaMa работает быстрее всего и может медленно работать на CPU. "
        "E2FGVI-HQ требует видеокарту NVIDIA с CUDA и использует соседние "
        "кадры для уменьшения мерцания. ProPainter — высококачественный "
        "временной режим. DiffuEraser экспериментален и работает очень "
        "медленно. Их большие модели загружаются по требованию. E2FGVI-HQ, "
        "ProPainter и используемая DiffuEraser модель ProPainter разрешены "
        "только для некоммерческого использования."
    ),
    "mode_lama": "Быстро — LaMa",
    "mode_e2fgvi": "Качество во времени — E2FGVI-HQ (требуется CUDA, медленнее)",
    "mode_propainter": (
        "Высокое качество — ProPainter (CUDA; модель по требованию)"
    ),
    "mode_diffueraser": (
        "Экспериментально — DiffuEraser (CUDA; по требованию; очень медленно)"
    ),
    "encoder_lossless": "FFV1 без потерь (CPU)",
    "output_quality_label": "Качество вывода",
    "output_quality_info": (
        "По умолчанию выбрано высокое качество. Видео без обнаруженного "
        "водяного знака сохраняются без перекодирования. Мастер-копия без "
        "потерь хранит обработанные кадры как FFV1/MKV и может быть очень "
        "большой. Ни один профиль не увеличивает разрешение."
    ),
    "quality_balanced": "Сбалансированно — меньше и быстрее (с потерями)",
    "quality_source_faithful": "Высокое качество — рекомендуется (с потерями)",
    "quality_lossless_master": "Мастер без потерь — FFV1/MKV (очень большой)",
    "select_heading": "### 📤 Выберите видео",
    "select_help": (
        "Нажмите **Обзор и добавление видео**, чтобы открыть системный выбор "
        "файлов Windows (Ctrl/Shift — выбор нескольких файлов). Нажмите ещё "
        "раз, чтобы добавить файлы, или перетащите несколько видео в список."
    ),
    "browse_button": "📁 Обзор и добавление видео",
    "selected_videos_label": "Выбранные видео",
    "process_button": "🚀 Очистить выбранные видео",
    "status_label": "Состояние обработки",
    "output_folder_label": "Папка результатов",
    "completed_outputs_label": "Готовые видео — доступны сразу",
    "instructions": (
        "---\n"
        "### 📝 Как это работает\n"
        "1. Выберите одно или несколько видео MP4, MOV, AVI или MKV\n"
        "2. Выберите LaMa, E2FGVI-HQ, ProPainter или экспериментальный DiffuEraser\n"
        "3. Выберите сбалансированный, высококачественный вывод или мастер без потерь\n"
        "4. Запустите очередь один раз; для стабильной работы GPU видео "
        "обрабатываются по одному\n"
        "5. Каждый готовый файл `*_clean` сразу появляется ниже и "
        "остаётся в указанной папке\n\n"
        "**Без ZIP:** результаты сохраняются отдельными видеофайлами."
    ),
    "footer": (
        "---\n"
        "Исходный проект: "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "Переносимая CUDA-сборка, пакетная обработка, локализация и "
        "E2FGVI-HQ: **Lilitari** · "
        "[Этот форк](https://github.com/andreipemberton/SoraWatermarkCleaner)"
    ),
    "phase_detect": "🔍 Поиск водяных знаков",
    "phase_remove": "🧹 Удаление водяных знаков",
    "phase_audio": "🎵 Сохранение аудио и метаданных",
    "progress_start": "🚀 Запуск видео {index}/{total}: {name}",
    "progress_complete": "✅ Очередь завершена",
    "no_videos": "⚠️ Сначала выберите одно или несколько видео.",
    "queue_start_failed": "❌ Не удалось запустить очередь: {error}",
    "queue_ready": (
        "⏳ В очереди {total} видео. Готовые файлы будут появляться ниже по "
        "одному.\n📂 Папка результатов: {folder}"
    ),
    "item_complete": (
        "✅ Готово {index}/{total}: {output}\nЗавершено: {completed}; ошибок: {failed}."
    ),
    "item_audio_warning": (
        "⚠️ Готово {index}/{total}: {output} (видео очищено, но объединить "
        "аудио не удалось).\nЗавершено: {completed}; ошибок: {failed}."
    ),
    "item_failed": (
        "❌ Ошибка {index}/{total}: {name}: {error}\n"
        "Завершено: {completed}; ошибок: {failed}. Очередь продолжается."
    ),
    "batch_summary": "✅ Завершено {completed} из {total} видео.",
    "batch_failures": "❌ Ошибок: {count}: {details}",
    "batch_warnings": "⚠️ Предупреждения: {details}",
    "audio_warning_detail": "{name}: не удалось объединить аудио",
    "single_missing": "⚠️ Сначала выберите видео.",
    "single_success": "✅ Сохранено: {output}",
    "single_audio_warning": (
        "⚠️ Водяной знак удалён, но объединить аудио не удалось. "
        "Очищенное видео без звука доступно как {output}."
    ),
    "single_failed": "❌ Ошибка обработки видео: {error}",
}


UKRAINIAN = {
    "language_label": "Мова",
    "header": (
        "# 🎬 Sora Watermark Cleaner\n"
        "### Видалення водяних знаків з одного відео або цілої добірки\n\n"
        "Виберіть одне або кілька відео. Кожен готовий результат з’явиться "
        "одразу та буде збережений у вказаній папці під назвою "
        "`<початкова-назва>_clean` у початковому контейнері або як MKV для "
        "майстер-копії без втрат."
    ),
    "runtime": (
        "**Прискорення:** {device} | YOLO {detector_precision}, пакет "
        "{detector_batch} | Вибраний модуль: {backend} | {encoder}"
    ),
    "backend_lama_ready": "LaMa FP32, пакет {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQ недоступний (потрібна CUDA)",
    "backend_propainter_ready": (
        "ProPainter доступний (CUDA; модель завантажується за потреби)"
    ),
    "backend_propainter_unavailable": (
        "ProPainter недоступний (потрібна CUDA)"
    ),
    "backend_diffueraser_ready": (
        "DiffuEraser доступний (експериментально; за потреби; дуже повільно)"
    ),
    "backend_diffueraser_unavailable": (
        "DiffuEraser недоступний (потрібна CUDA)"
    ),
    "cuda_required_error": (
        "Для {backend} потрібна відеокарта NVIDIA з CUDA. "
        "Виберіть LaMa для повільнішої роботи на CPU."
    ),
    "cleaning_mode_label": "Режим очищення",
    "cleaning_mode_info": (
        "LaMa працює найшвидше й має повільніший режим CPU. E2FGVI-HQ "
        "потребує відеокарту NVIDIA з CUDA та використовує сусідні кадри, "
        "щоб зменшити мерехтіння. ProPainter — високоякісний часовий режим. "
        "DiffuEraser експериментальний і дуже повільний. Їхні великі моделі "
        "завантажуються за потреби. E2FGVI-HQ, ProPainter і модель ProPainter, "
        "яку використовує DiffuEraser, призначені лише для некомерційного "
        "використання."
    ),
    "mode_lama": "Швидко — LaMa",
    "mode_e2fgvi": "Часова якість — E2FGVI-HQ (потрібна CUDA, повільніше)",
    "mode_propainter": (
        "Висока якість — ProPainter (CUDA; модель за потреби)"
    ),
    "mode_diffueraser": (
        "Експериментально — DiffuEraser (CUDA; за потреби; дуже повільно)"
    ),
    "encoder_lossless": "FFV1 без втрат (CPU)",
    "output_quality_label": "Якість виведення",
    "output_quality_info": (
        "За замовчуванням вибрано високу якість. Відео без виявленого "
        "водяного знака зберігаються без перекодування. Майстер-копія без "
        "втрат зберігає оброблені кадри як FFV1/MKV і може бути дуже великою. "
        "Жоден профіль не збільшує роздільну здатність."
    ),
    "quality_balanced": "Збалансовано — менше й швидше (зі втратами)",
    "quality_source_faithful": "Висока якість — рекомендовано (зі втратами)",
    "quality_lossless_master": "Майстер без втрат — FFV1/MKV (дуже великий)",
    "select_heading": "### 📤 Виберіть відео",
    "select_help": (
        "Натисніть **Огляд і додавання відео**, щоб відкрити системний вибір "
        "файлів Windows (Ctrl/Shift — вибір кількох файлів). Натисніть ще "
        "раз, щоб додати файли, або перетягніть кілька відео до списку."
    ),
    "browse_button": "📁 Огляд і додавання відео",
    "selected_videos_label": "Вибрані відео",
    "process_button": "🚀 Очистити вибрані відео",
    "status_label": "Стан обробки",
    "output_folder_label": "Папка результатів",
    "completed_outputs_label": "Готові відео — доступні одразу",
    "instructions": (
        "---\n"
        "### 📝 Як це працює\n"
        "1. Виберіть одне або кілька відео MP4, MOV, AVI чи MKV\n"
        "2. Виберіть LaMa, E2FGVI-HQ, ProPainter або експериментальний DiffuEraser\n"
        "3. Виберіть збалансований, високоякісний вихід або майстер без втрат\n"
        "4. Запустіть чергу один раз; для стабільної роботи GPU відео "
        "обробляються по одному\n"
        "5. Кожен готовий файл `*_clean` одразу з’являється нижче та "
        "залишається у вказаній папці\n\n"
        "**Без ZIP:** результати зберігаються окремими відеофайлами."
    ),
    "footer": (
        "---\n"
        "Початковий проєкт: "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "Портативна CUDA-збірка, пакетна обробка, локалізація та E2FGVI-HQ: "
        "**Lilitari** · "
        "[Цей форк](https://github.com/andreipemberton/SoraWatermarkCleaner)"
    ),
    "phase_detect": "🔍 Пошук водяних знаків",
    "phase_remove": "🧹 Видалення водяних знаків",
    "phase_audio": "🎵 Збереження аудіо та метаданих",
    "progress_start": "🚀 Запуск відео {index}/{total}: {name}",
    "progress_complete": "✅ Чергу завершено",
    "no_videos": "⚠️ Спочатку виберіть одне або кілька відео.",
    "queue_start_failed": "❌ Не вдалося запустити чергу: {error}",
    "queue_ready": (
        "⏳ У черзі {total} відео. Готові файли з’являтимуться нижче по "
        "одному.\n📂 Папка результатів: {folder}"
    ),
    "item_complete": (
        "✅ Готово {index}/{total}: {output}\n"
        "Завершено: {completed}; помилок: {failed}."
    ),
    "item_audio_warning": (
        "⚠️ Готово {index}/{total}: {output} (відео очищено, але об’єднати "
        "аудіо не вдалося).\nЗавершено: {completed}; помилок: {failed}."
    ),
    "item_failed": (
        "❌ Помилка {index}/{total}: {name}: {error}\n"
        "Завершено: {completed}; помилок: {failed}. Черга продовжується."
    ),
    "batch_summary": "✅ Завершено {completed} з {total} відео.",
    "batch_failures": "❌ Помилок: {count}: {details}",
    "batch_warnings": "⚠️ Попередження: {details}",
    "audio_warning_detail": "{name}: не вдалося об’єднати аудіо",
    "single_missing": "⚠️ Спочатку виберіть відео.",
    "single_success": "✅ Збережено: {output}",
    "single_audio_warning": (
        "⚠️ Водяний знак видалено, але об’єднати аудіо не вдалося. "
        "Очищене відео без звуку доступне як {output}."
    ),
    "single_failed": "❌ Помилка обробки відео: {error}",
}


GERMAN = {
    "language_label": "Sprache",
    "header": (
        "# 🎬 Sora Watermark Cleaner\n"
        "### Wasserzeichen aus einem Video oder einem ganzen Stapel entfernen\n\n"
        "Wählen Sie ein oder mehrere Videos aus. Jedes fertige Ergebnis "
        "erscheint sofort und wird im angegebenen Ausgabeordner als "
        "`<Originalname>_clean` im ursprünglichen Container oder als MKV-"
        "Verlustfrei-Master gespeichert."
    ),
    "runtime": (
        "**Beschleunigung:** {device} | YOLO {detector_precision}, Stapel "
        "{detector_batch} | Gewähltes Modul: {backend} | {encoder}"
    ),
    "backend_lama_ready": "LaMa FP32, Stapel {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": (
        "E2FGVI-HQ nicht verfügbar (CUDA erforderlich)"
    ),
    "backend_propainter_ready": (
        "ProPainter verfügbar (CUDA; Modell wird bei Bedarf geladen)"
    ),
    "backend_propainter_unavailable": (
        "ProPainter nicht verfügbar (CUDA erforderlich)"
    ),
    "backend_diffueraser_ready": (
        "DiffuEraser verfügbar (experimentell; bei Bedarf; sehr langsam)"
    ),
    "backend_diffueraser_unavailable": (
        "DiffuEraser nicht verfügbar (CUDA erforderlich)"
    ),
    "cuda_required_error": (
        "{backend} benötigt eine NVIDIA-GPU mit CUDA. "
        "Wählen Sie LaMa für den langsameren CPU-Modus."
    ),
    "cleaning_mode_label": "Bereinigungsmodus",
    "cleaning_mode_info": (
        "LaMa ist am schnellsten und bietet einen langsameren CPU-Modus. "
        "E2FGVI-HQ benötigt eine NVIDIA-GPU mit CUDA und verwendet benachbarte "
        "Frames, um Flimmern zu verringern. ProPainter ist die hochwertige "
        "zeitliche Option. DiffuEraser ist experimentell und sehr langsam. "
        "Die großen Modelle werden bei Bedarf geladen. E2FGVI-HQ, ProPainter "
        "und das von DiffuEraser verwendete ProPainter-Modell dürfen nur "
        "nichtkommerziell genutzt werden."
    ),
    "mode_lama": "Schnell — LaMa",
    "mode_e2fgvi": "Zeitliche Qualität — E2FGVI-HQ (CUDA nötig, langsamer)",
    "mode_propainter": (
        "Hohe Qualität — ProPainter (CUDA; Modell bei Bedarf)"
    ),
    "mode_diffueraser": (
        "Experimentell — DiffuEraser (CUDA; bei Bedarf; sehr langsam)"
    ),
    "encoder_lossless": "FFV1 verlustfrei (CPU)",
    "output_quality_label": "Ausgabequalität",
    "output_quality_info": (
        "Hohe Qualität ist voreingestellt. Videos ohne erkanntes "
        "Wasserzeichen bleiben ohne Neukodierung erhalten. Der verlustfreie "
        "Master speichert bearbeitete Frames als FFV1/MKV und kann extrem "
        "groß sein. Kein Profil skaliert die Auflösung hoch."
    ),
    "quality_balanced": "Ausgewogen — kleiner und schneller (verlustbehaftet)",
    "quality_source_faithful": "Hohe Qualität — empfohlen (verlustbehaftet)",
    "quality_lossless_master": "Verlustfreier Master — FFV1/MKV (sehr groß)",
    "select_heading": "### 📤 Videos auswählen",
    "select_help": (
        "Öffnen Sie mit **Videos durchsuchen und hinzufügen** die Windows-"
        "Dateiauswahl (Strg/Umschalt wählt mehrere Dateien). Klicken Sie "
        "erneut, um weitere Dateien hinzuzufügen, oder ziehen Sie mehrere "
        "Videos in die Liste."
    ),
    "browse_button": "📁 Videos durchsuchen und hinzufügen",
    "selected_videos_label": "Ausgewählte Videos",
    "process_button": "🚀 Ausgewählte Videos bereinigen",
    "status_label": "Verarbeitungsstatus",
    "output_folder_label": "Ausgabeordner",
    "completed_outputs_label": "Fertige Videos — sofort verfügbar",
    "instructions": (
        "---\n"
        "### 📝 So funktioniert es\n"
        "1. Wählen Sie ein oder mehrere MP4-, MOV-, AVI- oder MKV-Videos\n"
        "2. Wählen Sie LaMa, E2FGVI-HQ, ProPainter oder den experimentellen DiffuEraser\n"
        "3. Wählen Sie ausgewogene, hohe oder verlustfreie Ausgabequalität\n"
        "4. Starten Sie die Warteschlange einmal; für eine stabile GPU-"
        "Nutzung werden Videos nacheinander verarbeitet\n"
        "5. Jede fertige Datei `*_clean` erscheint sofort unten und "
        "bleibt im angegebenen Ausgabeordner\n\n"
        "**Kein ZIP-Schritt:** Ergebnisse bleiben einzelne Videodateien."
    ),
    "footer": (
        "---\n"
        "Originalprojekt von "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "Portable CUDA-Version, Stapelverarbeitung, Lokalisierung und "
        "E2FGVI-HQ-Erweiterungen von **Lilitari** · "
        "[Dieser Fork](https://github.com/andreipemberton/SoraWatermarkCleaner)"
    ),
    "phase_detect": "🔍 Wasserzeichen werden erkannt",
    "phase_remove": "🧹 Wasserzeichen werden entfernt",
    "phase_audio": "🎵 Audio und Metadaten werden erhalten",
    "progress_start": "🚀 Video {index}/{total} wird gestartet: {name}",
    "progress_complete": "✅ Warteschlange abgeschlossen",
    "no_videos": "⚠️ Wählen Sie zuerst ein oder mehrere Videos aus.",
    "queue_start_failed": (
        "❌ Die Verarbeitungswarteschlange konnte nicht gestartet werden: {error}"
    ),
    "queue_ready": (
        "⏳ {total} Video(s) in der Warteschlange. Fertige Dateien erscheinen "
        "unten einzeln.\n📂 Ausgabeordner: {folder}"
    ),
    "item_complete": (
        "✅ Fertig {index}/{total}: {output}\n"
        "Abgeschlossen: {completed}; fehlgeschlagen: {failed}."
    ),
    "item_audio_warning": (
        "⚠️ Fertig {index}/{total}: {output} (Video bereinigt, Audio konnte "
        "aber nicht zusammengeführt werden).\nAbgeschlossen: {completed}; "
        "fehlgeschlagen: {failed}."
    ),
    "item_failed": (
        "❌ Fehler {index}/{total}: {name}: {error}\n"
        "Abgeschlossen: {completed}; fehlgeschlagen: {failed}. "
        "Die Warteschlange wird fortgesetzt."
    ),
    "batch_summary": "✅ {completed} von {total} Video(s) abgeschlossen.",
    "batch_failures": "❌ Fehlgeschlagen: {count}: {details}",
    "batch_warnings": "⚠️ Warnungen: {details}",
    "audio_warning_detail": "{name}: Audio konnte nicht zusammengeführt werden",
    "single_missing": "⚠️ Wählen Sie zuerst ein Video aus.",
    "single_success": "✅ Gespeichert: {output}",
    "single_audio_warning": (
        "⚠️ Das Wasserzeichen wurde entfernt, das Audio konnte aber nicht "
        "zusammengeführt werden. Das bereinigte Video ohne Ton ist als "
        "{output} verfügbar."
    ),
    "single_failed": "❌ Fehler bei der Videoverarbeitung: {error}",
}


CHOCTAW = {
    "language_label": "Anumpa",
    "header": (
        "# 🎬 Sora Watermark Cleaner\n"
        "### Video achʋffa / video lawa a̱ watermark kashuffi\n\n"
        "Video achʋffa / video lawa a̱ atokoli. Output achʋffa moma yʋt "
        "lushoma ma̱, mihmak haiyaka micha output folder anu̱ka "
        "`<original-name>_clean` hochefo micha source container, or lossless "
        "master ka MKV hosh ilatoba."
    ),
    "runtime": (
        "**Pʋlhki:** {device} | YOLO {detector_precision} batch "
        "{detector_batch} | Backend atokolit: {backend} | {encoder}"
    ),
    "backend_lama_ready": "LaMa FP32 batch {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": (
        "E2FGVI-HQ unavailable (CUDA yʋt poiyulla)"
    ),
    "backend_propainter_ready": (
        "ProPainter available (CUDA; model yʋt need ma̱ download)"
    ),
    "backend_propainter_unavailable": (
        "ProPainter unavailable (CUDA yʋt poiyulla)"
    ),
    "backend_diffueraser_ready": (
        "DiffuEraser available (experimental; need ma̱ download; sʋlaha fehna)"
    ),
    "backend_diffueraser_unavailable": (
        "DiffuEraser unavailable (CUDA yʋt poiyulla)"
    ),
    "cuda_required_error": (
        "{backend} yʋt NVIDIA CUDA GPU a̱ poiyulla. "
        "CPU sʋlaha isht toksʋli ka, LaMa a̱ atokoli."
    ),
    "cleaning_mode_label": "Kashuffi mode",
    "cleaning_mode_info": (
        "LaMa yʋt pʋlhki moma; CPU fallback yʋt sʋlaha. "
        "E2FGVI-HQ yʋt NVIDIA CUDA GPU a̱ poiyulla micha neighboring "
        "frames isht flicker a̱ iskitinichi. ProPainter yʋt temporal high "
        "quality mode. DiffuEraser yʋt experimental micha sʋlaha fehna. "
        "Model holisso yʋt need ma̱ download. E2FGVI-HQ, ProPainter, micha "
        "DiffuEraser im ProPainter prior yʋt commercial use kiyo."
    ),
    "mode_lama": "Pʋlhki — LaMa",
    "mode_e2fgvi": ("Temporal achukma — E2FGVI-HQ (CUDA yʋt poiyulla; sʋlaha)"),
    "mode_propainter": (
        "High quality — ProPainter (CUDA; model yʋt need ma̱ download)"
    ),
    "mode_diffueraser": (
        "Experimental — DiffuEraser (CUDA; need ma̱ download; sʋlaha fehna)"
    ),
    "encoder_lossless": "FFV1 lossless master (CPU)",
    "output_quality_label": "Output quality",
    "output_quality_info": (
        "High quality yʋt default. Watermark ik pisa video yʋt re-encode "
        "kiyo hosh ilatoba. Lossless master yʋt frame kashofa FFV1/MKV hosh "
        "ilhpakchi, amba file yʋt holisso. Profile ikbi moma yʋt upscale kiyo."
    ),
    "quality_balanced": "Balanced — file iskitini micha pʋlhki (lossy)",
    "quality_source_faithful": "High quality — recommended (lossy)",
    "quality_lossless_master": "Lossless master — FFV1/MKV (file holisso)",
    "select_heading": "### 📤 Video atokoli",
    "select_help": (
        "Windows multi-file picker a̱ tiwwi ka, "
        "**Video yopisa micha ibani** a̱ click. Ctrl/Shift isht file "
        "lawa a̱ atokoli. File inla a̱ ibani ka, button a̱ falamʋt "
        "click, or video lawa a̱ list anu̱ka shalachi micha akka pila."
    ),
    "browse_button": "📁 Video yopisa micha ibani",
    "selected_videos_label": "Video atokoli",
    "process_button": "🚀 Video atokoli a̱ kashuffi",
    "status_label": "Toksʋli status",
    "output_folder_label": "Output folder",
    "completed_outputs_label": "Video lushoma — mihmak available",
    "instructions": (
        "---\n"
        "### 📝 Isht toksʋli\n"
        "1. MP4, MOV, AVI, or MKV video achʋffa / video lawa a̱ atokoli\n"
        "2. LaMa / E2FGVI-HQ / ProPainter / experimental DiffuEraser a̱ atokoli\n"
        "3. Balanced, high quality, or lossless master a̱ atokoli\n"
        "4. Queue a̱ achʋffa ishtia; GPU yʋt stable toksʋli ka, video "
        "yʋt achʋffa hosh toksʋli\n"
        "5. File `*_clean` achʋffa moma yʋt lushoma ma̱, mihmak "
        "haiyaka micha output folder anu̱ka ilatoba\n\n"
        "**ZIP kiyo:** output yʋt individual video file hosh ilatoba."
    ),
    "footer": (
        "---\n"
        "Original project yʋt "
        "[linkedlist771](https://github.com/linkedlist771) immi · "
        "Portable CUDA, batch, localization, micha E2FGVI-HQ "
        "enhancements yʋt **Lilitari** immi · "
        "[Fork ilʋppa](https://github.com/andreipemberton/SoraWatermarkCleaner)"
    ),
    "phase_detect": "🔍 Watermark pisa",
    "phase_remove": "🧹 Watermark kashuffi",
    "phase_audio": "🎵 Audio micha metadata a̱ ihollo",
    "progress_start": "🚀 Video {index}/{total} ishtia: {name}",
    "progress_complete": "✅ Queue yʋt lushoma",
    "no_videos": "⚠️ Ʋmmona, video achʋffa / video lawa a̱ atokoli.",
    "queue_start_failed": "❌ Processing queue yʋt ishtia kiyo: {error}",
    "queue_ready": (
        "⏳ Queue: video {total}. File lushoma yʋt achʋffa hosh "
        "haiyaka.\n📂 Output folder: {folder}"
    ),
    "item_complete": (
        "✅ Lushoma {index}/{total}: {output}\nLushoma {completed}; tibʋlli {failed}."
    ),
    "item_audio_warning": (
        "⚠️ Lushoma {index}/{total}: {output} "
        "(video yʋt kashofa, amba audio merge yʋt tibʋlli).\n"
        "Lushoma {completed}; tibʋlli {failed}."
    ),
    "item_failed": (
        "❌ Tibʋlli {index}/{total}: {name}: {error}\n"
        "Lushoma {completed}; tibʋlli {failed}. Queue yʋt maha̱ya."
    ),
    "batch_summary": "✅ Video {completed}/{total} yʋt lushoma.",
    "batch_failures": "❌ Tibʋlli {count}: {details}",
    "batch_warnings": "⚠️ Warning: {details}",
    "audio_warning_detail": "{name}: audio ittichakʋli yʋt tibʋlli",
    "single_missing": "⚠️ Ʋmmona, video a̱ atokoli.",
    "single_success": "✅ Ilatoba: {output}",
    "single_audio_warning": (
        "⚠️ Watermark a̱ kashuffi tuk, amba audio merge yʋt tibʋlli. "
        "Audio kiyo video kashofa output yʋt {output}."
    ),
    "single_failed": "❌ Video toksʋli tibʋlli: {error}",
}


TRANSLATIONS = {
    "en": ENGLISH,
    "ru": RUSSIAN,
    "uk": UKRAINIAN,
    "de": GERMAN,
    "cho": CHOCTAW,
}

_OPTIONAL_MODEL_SETUP_TRANSLATIONS = {
    "en": {
        "noncommercial_accept_label": (
            "I understand that E2FGVI-HQ, ProPainter, and DiffuEraser's "
            "ProPainter prior are for non-commercial use only"
        ),
        "noncommercial_accept_info": (
            "Required only when preparing ProPainter or DiffuEraser. "
            "Their verified model packs download on demand."
        ),
        "noncommercial_accept_error": (
            "Review and accept the non-commercial model terms before "
            "preparing {backend}."
        ),
        "model_setup_progress": (
            "Preparing {backend}: {artifact} ({percent}%)"
        ),
    },
    "ru": {
        "noncommercial_accept_label": (
            "Я понимаю, что E2FGVI-HQ, ProPainter и используемая "
            "DiffuEraser модель ProPainter разрешены только для "
            "некоммерческого использования"
        ),
        "noncommercial_accept_info": (
            "Требуется только для подготовки ProPainter или DiffuEraser. "
            "Проверенные модели загружаются по требованию."
        ),
        "noncommercial_accept_error": (
            "Ознакомьтесь и примите условия некоммерческого использования "
            "моделей перед подготовкой {backend}."
        ),
        "model_setup_progress": (
            "Подготовка {backend}: {artifact} ({percent}%)"
        ),
    },
    "uk": {
        "noncommercial_accept_label": (
            "Я розумію, що E2FGVI-HQ, ProPainter і модель ProPainter, яку "
            "використовує DiffuEraser, призначені лише для некомерційного "
            "використання"
        ),
        "noncommercial_accept_info": (
            "Потрібно лише для підготовки ProPainter або DiffuEraser. "
            "Перевірені моделі завантажуються на вимогу."
        ),
        "noncommercial_accept_error": (
            "Перегляньте й прийміть умови некомерційного використання "
            "моделей перед підготовкою {backend}."
        ),
        "model_setup_progress": (
            "Підготовка {backend}: {artifact} ({percent}%)"
        ),
    },
    "de": {
        "noncommercial_accept_label": (
            "Mir ist bewusst, dass E2FGVI-HQ, ProPainter und das von "
            "DiffuEraser verwendete ProPainter-Modell nur nichtkommerziell "
            "genutzt werden dürfen"
        ),
        "noncommercial_accept_info": (
            "Nur zur Vorbereitung von ProPainter oder DiffuEraser nötig. "
            "Die geprüften Modellpakete werden bei Bedarf geladen."
        ),
        "noncommercial_accept_error": (
            "Prüfen und akzeptieren Sie vor der Vorbereitung von {backend} "
            "die Bedingungen zur nichtkommerziellen Modellnutzung."
        ),
        "model_setup_progress": (
            "{backend} wird vorbereitet: {artifact} ({percent} %)"
        ),
    },
    "cho": {
        "noncommercial_accept_label": (
            "E2FGVI-HQ, ProPainter, micha DiffuEraser im ProPainter prior "
            "yʋt commercial use kiyo hosh iti̱ tanampo"
        ),
        "noncommercial_accept_info": (
            "ProPainter ho̱ DiffuEraser isht hoponi haklo a̱ poiyohmi. "
            "Model pack yʋt need ma̱ download."
        ),
        "noncommercial_accept_error": (
            "{backend} isht hoponi hinla ka, non-commercial model terms "
            "a̱ pisa micha iti̱ tanampo."
        ),
        "model_setup_progress": (
            "{backend} isht hoponi: {artifact} ({percent}%)"
        ),
    },
}

for _language, _strings in _OPTIONAL_MODEL_SETUP_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_strings)


def normalize_language(language: str | None) -> str:
    """Return a supported locale code, defaulting explicitly to English."""
    return language if language in TRANSLATIONS else DEFAULT_LANGUAGE


def tr(language: str | None, key: str, **values: Any) -> str:
    """Translate one key, falling back to English for missing entries."""
    locale = normalize_language(language)
    template = TRANSLATIONS[locale].get(key, ENGLISH[key])
    return template.format(**values)


def validate_translations() -> dict[str, list[str]]:
    """Return any missing keys by locale; an empty dictionary is valid."""
    english_keys = set(ENGLISH)
    return {
        locale: sorted(english_keys - set(translations))
        for locale, translations in TRANSLATIONS.items()
        if english_keys - set(translations)
    }
