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
        "### Remove watermarks, upscale videos, or do both — one video or a "
        "whole batch\n\n"
        "Watermark removal is on by default and saves "
        "`<original-name>_clean`. Turn it off for NVIDIA upscale-only output "
        "named `<original-name>_upscaled`. With both stages enabled, separate "
        "`<original-name>_clean_upscaled` derivatives are also saved. Each "
        "finished result appears immediately in the listed output folder."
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
    "process_button": "🚀 Process selected videos",
    "status_label": "Processing status",
    "output_folder_label": "Output folder",
    "completed_outputs_label": "Completed videos — available immediately",
    "instructions": (
        "---\n"
        "### 📝 How it works\n"
        "1. Select one or many MP4, MOV, AVI, or MKV videos\n"
        "2. Leave **Remove watermarks** on (the default) to clean, or turn it "
        "off for NVIDIA upscale-only processing\n"
        "3. When cleaning, choose the engine, mask coverage, and output quality\n"
        "4. Optionally enable NVIDIA upscaling; it is selected automatically "
        "when watermark removal is off\n"
        "5. Start the queue once; videos run one at a time for stable GPU use\n"
        "6. Results appear immediately as `*_clean`, `*_clean_upscaled`, or "
        "`*_upscaled` and remain in the listed output folder\n\n"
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
        "### Удаляйте водяные знаки, масштабируйте видео или выполняйте оба "
        "этапа — для одного файла или целой партии\n\n"
        "Удаление водяных знаков включено по умолчанию и сохраняет "
        "`<исходное-имя>_clean`. Выключите его для режима только "
        "масштабирования NVIDIA с именем `<исходное-имя>_upscaled`. Если "
        "включены оба этапа, также сохраняются отдельные производные "
        "`<исходное-имя>_clean_upscaled`. Каждый готовый результат сразу "
        "появляется в указанной папке."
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
    "process_button": "🚀 Обработать выбранные видео",
    "status_label": "Состояние обработки",
    "output_folder_label": "Папка результатов",
    "completed_outputs_label": "Готовые видео — доступны сразу",
    "instructions": (
        "---\n"
        "### 📝 Как это работает\n"
        "1. Выберите одно или несколько видео MP4, MOV, AVI или MKV\n"
        "2. Оставьте **Удалять водяные знаки** включённым (по умолчанию) для "
        "очистки или выключите его для режима только масштабирования NVIDIA\n"
        "3. Для очистки выберите движок, покрытие маски и качество вывода\n"
        "4. При желании включите масштабирование NVIDIA; при выключенном "
        "удалении оно выбирается автоматически\n"
        "5. Запустите очередь один раз; для стабильной работы GPU видео "
        "обрабатываются по одному\n"
        "6. Результаты сразу появляются как `*_clean`, `*_clean_upscaled` или "
        "`*_upscaled` и остаются в указанной папке\n\n"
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
        "### Видаляйте водяні знаки, масштабуйте відео або виконуйте обидва "
        "етапи — для одного файла чи цілої добірки\n\n"
        "Видалення водяних знаків увімкнено за замовчуванням і зберігає "
        "`<початкова-назва>_clean`. Вимкніть його для режиму лише "
        "масштабування NVIDIA з назвою `<початкова-назва>_upscaled`. Якщо "
        "ввімкнено обидва етапи, також зберігаються окремі похідні "
        "`<початкова-назва>_clean_upscaled`. Кожен готовий результат одразу "
        "з’являється у вказаній папці."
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
    "process_button": "🚀 Обробити вибрані відео",
    "status_label": "Стан обробки",
    "output_folder_label": "Папка результатів",
    "completed_outputs_label": "Готові відео — доступні одразу",
    "instructions": (
        "---\n"
        "### 📝 Як це працює\n"
        "1. Виберіть одне або кілька відео MP4, MOV, AVI чи MKV\n"
        "2. Залиште **Видаляти водяні знаки** увімкненим (типово) для "
        "очищення або вимкніть його для режиму лише масштабування NVIDIA\n"
        "3. Для очищення виберіть рушій, покриття маски та якість виведення\n"
        "4. За бажанням увімкніть масштабування NVIDIA; коли видалення "
        "вимкнено, воно вибирається автоматично\n"
        "5. Запустіть чергу один раз; для стабільної роботи GPU відео "
        "обробляються по одному\n"
        "6. Результати одразу з’являються як `*_clean`, "
        "`*_clean_upscaled` або `*_upscaled` і залишаються у вказаній папці\n\n"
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
        "### Wasserzeichen entfernen, Videos hochskalieren oder beides — "
        "einzeln oder im Stapel\n\n"
        "Die Wasserzeichenentfernung ist standardmäßig aktiviert und "
        "speichert `<Originalname>_clean`. Schalten Sie sie für reine "
        "NVIDIA-Hochskalierung mit dem Namen `<Originalname>_upscaled` aus. "
        "Sind beide Schritte aktiviert, werden zusätzlich separate "
        "`<Originalname>_clean_upscaled`-Ableitungen gespeichert. Jedes "
        "fertige Ergebnis erscheint sofort im angegebenen Ausgabeordner."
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
    "process_button": "🚀 Ausgewählte Videos verarbeiten",
    "status_label": "Verarbeitungsstatus",
    "output_folder_label": "Ausgabeordner",
    "completed_outputs_label": "Fertige Videos — sofort verfügbar",
    "instructions": (
        "---\n"
        "### 📝 So funktioniert es\n"
        "1. Wählen Sie ein oder mehrere MP4-, MOV-, AVI- oder MKV-Videos\n"
        "2. Lassen Sie **Wasserzeichen entfernen** zum Bereinigen aktiviert "
        "(Standard) oder schalten Sie es für reine NVIDIA-Hochskalierung aus\n"
        "3. Wählen Sie zum Bereinigen Engine, Maskenabdeckung und "
        "Ausgabequalität\n"
        "4. Aktivieren Sie NVIDIA-Hochskalierung bei Bedarf; bei "
        "ausgeschalteter Entfernung wird sie automatisch ausgewählt\n"
        "5. Starten Sie die Warteschlange einmal; für eine stabile GPU-"
        "Nutzung werden Videos nacheinander verarbeitet\n"
        "6. Ergebnisse erscheinen sofort als `*_clean`, "
        "`*_clean_upscaled` oder `*_upscaled` und bleiben im angegebenen "
        "Ausgabeordner\n\n"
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
        "### Watermark a̱ kashuffi, video a̱ upscale, keyu ho̱ yʋmmak tuklo — "
        "video achʋffa / video lawa\n\n"
        "Watermark removal yʋt default ma̱ on micha "
        "`<original-name>_clean` a̱ ilatoba. Off ma̱ NVIDIA upscale-only yʋt "
        "`<original-name>_upscaled` a̱ ilatoba. Removal micha NVIDIA tuklo on "
        "ma̱ separate `<original-name>_clean_upscaled` derivative a̱ ilatoba. "
        "Output lushoma achʋffa moma yʋt mihmak output folder anu̱ka haiyaka."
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
    "process_button": "🚀 Video atokoli a̱ toksʋli",
    "status_label": "Toksʋli status",
    "output_folder_label": "Output folder",
    "completed_outputs_label": "Video lushoma — mihmak available",
    "instructions": (
        "---\n"
        "### 📝 Isht toksʋli\n"
        "1. MP4, MOV, AVI, or MKV video achʋffa / video lawa a̱ atokoli\n"
        "2. Cleaning ka **Watermark a̱ kashuffi** on a̱ kanchi (default); "
        "NVIDIA upscale-only ka off\n"
        "3. Cleaning ka engine, mask coverage, micha output quality a̱ atokoli\n"
        "4. NVIDIA upscale a̱ need ma̱ on; watermark removal off ma̱ yʋt "
        "automatically atokoli\n"
        "5. Queue a̱ achʋffa ishtia; GPU yʋt stable toksʋli ka, video yʋt "
        "achʋffa hosh toksʋli\n"
        "6. Output yʋt `*_clean`, `*_clean_upscaled`, keyu ho̱ `*_upscaled` "
        "hosh mihmak haiyaka micha output folder anu̱ka ilatoba\n\n"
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

_MASK_COVERAGE_TRANSLATIONS = {
    "en": {
        "mask_coverage_label": "Mask coverage",
        "mask_coverage_info": (
            "Controls how detected watermark boxes are stabilized across "
            "frames and expanded before inpainting. Standard is recommended. "
            "Wider catches stubborn edges but reconstructs more of the "
            "source image."
        ),
        "mask_coverage_conservative": (
            "Conservative — preserve more of the source"
        ),
        "mask_coverage_standard": "Standard — recommended",
        "mask_coverage_wider": "Wider — stronger edge coverage",
    },
    "ru": {
        "mask_coverage_label": "Покрытие маски",
        "mask_coverage_info": (
            "Определяет, насколько рамки водяного знака стабилизируются между "
            "кадрами и расширяются перед восстановлением. Рекомендуется "
            "стандартный режим. Расширенный лучше захватывает стойкие края, "
            "но восстанавливает большую область исходного изображения."
        ),
        "mask_coverage_conservative": (
            "Консервативное — сохраняет больше исходного изображения"
        ),
        "mask_coverage_standard": "Стандартное — рекомендуется",
        "mask_coverage_wider": (
            "Расширенное — усиленное покрытие краёв"
        ),
    },
    "uk": {
        "mask_coverage_label": "Покриття маски",
        "mask_coverage_info": (
            "Визначає, наскільки рамки водяного знака стабілізуються між "
            "кадрами та розширюються перед відновленням. Рекомендовано "
            "стандартний режим. Розширений краще охоплює стійкі краї, але "
            "відновлює більшу ділянку оригінального зображення."
        ),
        "mask_coverage_conservative": (
            "Обережне — зберігає більше оригінального зображення"
        ),
        "mask_coverage_standard": "Стандартне — рекомендовано",
        "mask_coverage_wider": (
            "Розширене — посилене охоплення країв"
        ),
    },
    "de": {
        "mask_coverage_label": "Maskenabdeckung",
        "mask_coverage_info": (
            "Legt fest, wie stark erkannte Wasserzeichenrahmen zwischen den "
            "Einzelbildern stabilisiert und vor dem Inpainting erweitert "
            "werden. Standard wird empfohlen. Breiter erfasst hartnäckige "
            "Randreste besser, rekonstruiert aber mehr vom Originalbild."
        ),
        "mask_coverage_conservative": (
            "Konservativ — mehr vom Originalbild erhalten"
        ),
        "mask_coverage_standard": "Standard — empfohlen",
        "mask_coverage_wider": "Breiter — stärkere Randabdeckung",
    },
    "cho": {
        "mask_coverage_label": "Mask coverage",
        "mask_coverage_info": (
            "Preset yʋt watermark bbox a̱ temporal smoothing isht ʋlhpisa "
            "micha inpainting ʋmmona mask padding a̱ atokoli. Standard yʋt "
            "recommended. Wider yʋt watermark edge lawa a̱ cover, amba source "
            "frame lawa a̱ reconstruct."
        ),
        "mask_coverage_conservative": (
            "Conservative — source frame lawa a̱ ihollo"
        ),
        "mask_coverage_standard": "Standard — recommended",
        "mask_coverage_wider": (
            "Wider — watermark edge lawa a̱ cover"
        ),
    },
}

for _language, _strings in _MASK_COVERAGE_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_strings)

_POSTPROCESS_TRANSLATIONS = {
    "en": {
        "watermark_removal_label": "Remove watermarks",
        "watermark_removal_info": (
            "Enabled by default. Turn this off to upscale the selected source "
            "videos directly with NVIDIA Video Super Resolution. Upscale-only "
            "mode leaves every source unchanged and saves a separate "
            "`<original-name>_upscaled` derivative."
        ),
        "processing_action_required": (
            "Enable watermark removal or select NVIDIA Video Super Resolution."
        ),
        "runtime_upscale_only": (
            "**Acceleration:** {device} | Watermark removal: off | "
            "Upscale-only mode"
        ),
        "postprocess_label": "Optional post-process",
        "postprocess_info": (
            "NVIDIA Video Super Resolution creates separate lossy upscaled "
            "derivatives while preserving aspect ratio. With watermark "
            "removal enabled, it runs after cleaning and keeps every native "
            "`*_clean` file. With removal disabled, it upscales the selected "
            "source videos directly and leaves them unchanged. First use "
            "downloads the pinned NVIDIA VFX runtime after you accept "
            "NVIDIA's separate terms."
        ),
        "postprocess_none": "None — do not upscale",
        "postprocess_nvidia": (
            "NVIDIA Video Super Resolution — upscale selected videos (CUDA)"
        ),
        "nvidia_target_label": "NVIDIA upscale target",
        "nvidia_target_info": (
            "Choose an aspect-preserving FHD, QHD, or UHD envelope, or an "
            "explicit scale. NVIDIA VFX supports up to 4x."
        ),
        "nvidia_target_fhd": "FHD — fit within 1920×1080",
        "nvidia_target_qhd": "QHD — fit within 2560×1440",
        "nvidia_target_uhd": "UHD — fit within 3840×2160 (default)",
        "nvidia_target_scale_1_5x": "1.5x",
        "nvidia_target_scale_2x": "2x",
        "nvidia_target_scale_3x": "3x",
        "nvidia_target_scale_4x": "4x (maximum)",
        "nvidia_quality_label": "NVIDIA quality",
        "nvidia_quality_info": (
            "Clean High is the default for clean source video. Clean Ultra "
            "favors detail; Compressed applies artifact suppression."
        ),
        "nvidia_quality_clean_high": "Clean High — recommended",
        "nvidia_quality_clean_ultra": "Clean Ultra — maximum detail",
        "nvidia_quality_compressed": "Compressed — suppress artifacts",
        "nvidia_terms_accept_label": (
            "I accept the NVIDIA Software License Agreement, AI Product Terms, "
            "and Open Model License for this optional download"
        ),
        "nvidia_terms_accept_info": (
            "Required before first use. The pinned NVIDIA VFX 0.1.0.1 wheel "
            "(about 468 MiB download; about 793 MiB installed) is stored only "
            "under user_data. It is not included in either portable ZIP. "
            "Review the [NVIDIA Software License Agreement]"
            "(https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "nvidia-software-license-agreement/), [AI Product Terms]"
            "(https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "product-specific-terms-for-ai-products/), and [Open Model License]"
            "(https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "nvidia-open-model-license/)."
        ),
        "nvidia_terms_accept_error": (
            "Accept NVIDIA's separate terms before installing or using "
            "NVIDIA Video Super Resolution."
        ),
        "runtime_postprocess": " | Post-process: {postprocess}",
        "postprocess_none_status": "none",
        "postprocess_nvidia_ready": (
            "NVIDIA Video Super Resolution ready"
        ),
        "postprocess_nvidia_first_use": (
            "NVIDIA Video Super Resolution needs its first-use runtime download"
        ),
        "postprocess_nvidia_unavailable": (
            "NVIDIA Video Super Resolution unavailable "
            "(Windows x64, portable CPython 3.12, NVIDIA CUDA required)"
        ),
        "phase_release_cleaner": "Releasing watermark-removal models",
        "phase_prepare_upscaler": "Preparing NVIDIA Video Super Resolution",
        "phase_upscale": "Upscaling with NVIDIA Video Super Resolution",
        "upscale_phase_start": (
            "Starting NVIDIA Video Super Resolution for {total} eligible "
            "video(s). Every input file remains unchanged."
        ),
        "upscale_only_phase_start": (
            "Watermark removal is off. NVIDIA Video Super Resolution is "
            "starting for {total} eligible source video(s). Original files "
            "remain unchanged."
        ),
        "item_upscale_complete": (
            "Upscaled {index}/{total}: {output}. Input file retained."
        ),
        "item_upscale_failed": (
            "Upscale failed {index}/{total}: {name}: {error}. "
            "Input file retained."
        ),
        "upscale_setup_failed": (
            "NVIDIA Video Super Resolution could not start: {error}. "
            "All input files remain unchanged."
        ),
        "batch_upscale_summary": (
            "NVIDIA Video Super Resolution created {completed} of {total} "
            "eligible derivative(s)."
        ),
        "batch_upscale_failures": "NVIDIA upscaling failed {count}: {details}",
        "upscale_skipped_resolution": (
            "{name}: skipped at {width}x{height}; the selected target would "
            "not enlarge it without downscaling; the input file was kept"
        ),
        "upscale_skipped_vfr": (
            "{name}: skipped because its timing appears variable-frame-rate; "
            "the input file was kept"
        ),
        "upscale_skipped_hdr": (
            "{name}: skipped because the initial NVIDIA path accepts SDR "
            "8-bit input only; the input file was kept"
        ),
        "upscale_skipped_rotation": (
            "{name}: skipped because it uses rotation/display-matrix metadata; "
            "the input file was kept"
        ),
        "upscale_skipped_sar": (
            "{name}: skipped because it uses non-square pixels ({sar}); "
            "the input file was kept"
        ),
        "upscale_mux_warning": (
            "{name}: upscale completed with a stream-preservation warning: "
            "{details}"
        ),
        "stop_button": "Stop current batch",
        "cancel_requested": (
            "Stop requested. The current operation will stop at the next "
            "safe point."
        ),
        "batch_cancelled": (
            "Batch stopped by user; completed outputs and input files were kept."
        ),
    },
    "ru": {
        "watermark_removal_label": "Удалять водяные знаки",
        "watermark_removal_info": (
            "Включено по умолчанию. Отключите, чтобы масштабировать выбранные "
            "исходные видео напрямую с помощью NVIDIA Video Super Resolution. "
            "Режим только масштабирования не изменяет исходные файлы и "
            "сохраняет отдельные производные "
            "`<исходное-имя>_upscaled`."
        ),
        "processing_action_required": (
            "Включите удаление водяных знаков или выберите NVIDIA Video "
            "Super Resolution."
        ),
        "runtime_upscale_only": (
            "**Ускорение:** {device} | Удаление водяных знаков: выключено | "
            "Режим только масштабирования"
        ),
        "postprocess_label": "Дополнительная обработка",
        "postprocess_info": (
            "NVIDIA Video Super Resolution создаёт отдельные производные с "
            "потерями, сохраняя соотношение сторон. Когда удаление водяных "
            "знаков включено, масштабирование выполняется после очистки и "
            "каждый исходный файл `*_clean` сохраняется. Когда удаление "
            "выключено, выбранные исходные видео масштабируются напрямую и "
            "остаются без изменений. При первом использовании закреплённая "
            "среда NVIDIA VFX загружается только после принятия отдельных "
            "условий NVIDIA."
        ),
        "postprocess_none": "Нет — не масштабировать",
        "postprocess_nvidia": (
            "NVIDIA Video Super Resolution — масштабировать выбранные видео (CUDA)"
        ),
        "nvidia_target_label": "Целевой размер NVIDIA",
        "nvidia_target_info": (
            "Выберите FHD, QHD или UHD с сохранением пропорций либо точный "
            "масштаб. NVIDIA VFX поддерживает увеличение до 4x."
        ),
        "nvidia_target_fhd": "FHD — вписать в 1920×1080",
        "nvidia_target_qhd": "QHD — вписать в 2560×1440",
        "nvidia_target_uhd": "UHD — вписать в 3840×2160 (по умолчанию)",
        "nvidia_target_scale_1_5x": "1,5x",
        "nvidia_target_scale_2x": "2x",
        "nvidia_target_scale_3x": "3x",
        "nvidia_target_scale_4x": "4x (максимум)",
        "nvidia_quality_label": "Качество NVIDIA",
        "nvidia_quality_info": (
            "«Чистое — высокое» рекомендуется для чистого видео. «Чистое — "
            "ультра» усиливает детализацию; «Сжатое» подавляет артефакты."
        ),
        "nvidia_quality_clean_high": "Чистое — высокое (рекомендуется)",
        "nvidia_quality_clean_ultra": "Чистое — ультра (максимум деталей)",
        "nvidia_quality_compressed": "Сжатое — подавление артефактов",
        "nvidia_terms_accept_label": (
            "Я принимаю NVIDIA Software License Agreement, AI Product Terms "
            "и Open Model License для этой дополнительной загрузки"
        ),
        "nvidia_terms_accept_info": (
            "Требуется до первого запуска. Закреплённый пакет NVIDIA VFX "
            "0.1.0.1 (около 468 МиБ при загрузке и 793 МиБ после установки) "
            "хранится только в user_data и не входит ни в один portable ZIP. "
            "Ознакомьтесь с [NVIDIA Software License Agreement]"
            "(https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "nvidia-software-license-agreement/), [AI Product Terms]"
            "(https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "product-specific-terms-for-ai-products/) и [Open Model License]"
            "(https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "nvidia-open-model-license/)."
        ),
        "nvidia_terms_accept_error": (
            "Примите отдельные условия NVIDIA перед установкой или запуском "
            "NVIDIA Video Super Resolution."
        ),
        "runtime_postprocess": " | Доп. обработка: {postprocess}",
        "postprocess_none_status": "нет",
        "postprocess_nvidia_ready": (
            "NVIDIA Video Super Resolution готов"
        ),
        "postprocess_nvidia_first_use": (
            "Для NVIDIA Video Super Resolution нужна первая загрузка среды"
        ),
        "postprocess_nvidia_unavailable": (
            "NVIDIA Video Super Resolution недоступен "
            "(нужны Windows x64, portable CPython 3.12 и NVIDIA CUDA)"
        ),
        "phase_release_cleaner": "Выгрузка моделей удаления водяного знака",
        "phase_prepare_upscaler": "Подготовка NVIDIA Video Super Resolution",
        "phase_upscale": "Масштабирование с NVIDIA Video Super Resolution",
        "upscale_phase_start": (
            "NVIDIA Video Super Resolution запускается для {total} подходящих "
            "видео. Все входные файлы останутся без изменений."
        ),
        "upscale_only_phase_start": (
            "Удаление водяных знаков отключено. NVIDIA Video Super Resolution "
            "запускается для {total} подходящих исходных видео. Исходные файлы "
            "останутся без изменений."
        ),
        "item_upscale_complete": (
            "Масштабировано {index}/{total}: {output}. "
            "Входной файл сохранён."
        ),
        "item_upscale_failed": (
            "Ошибка масштабирования {index}/{total}: {name}: {error}. "
            "Входной файл сохранён."
        ),
        "upscale_setup_failed": (
            "Не удалось запустить NVIDIA Video Super Resolution: {error}. "
            "Все входные файлы останутся без изменений."
        ),
        "batch_upscale_summary": (
            "NVIDIA Video Super Resolution создал {completed} из {total} "
            "подходящих версий."
        ),
        "batch_upscale_failures": "Ошибок NVIDIA: {count}: {details}",
        "upscale_skipped_resolution": (
            "{name}: пропущено при {width}x{height}; выбранная цель не увеличит "
            "видео без уменьшения; входной файл сохранён"
        ),
        "upscale_skipped_vfr": (
            "{name}: пропущено из-за вероятной переменной частоты кадров; "
            "входной файл сохранён"
        ),
        "upscale_skipped_hdr": (
            "{name}: пропущено, потому что первая версия пути NVIDIA принимает "
            "только SDR 8-бит; входной файл сохранён"
        ),
        "upscale_skipped_rotation": (
            "{name}: пропущено из-за метаданных поворота/матрицы отображения; "
            "входной файл сохранён"
        ),
        "upscale_skipped_sar": (
            "{name}: пропущено из-за неквадратных пикселей ({sar}); "
            "входной файл сохранён"
        ),
        "upscale_mux_warning": (
            "{name}: масштабирование завершено с предупреждением о сохранении "
            "потоков: {details}"
        ),
        "stop_button": "Остановить текущую очередь",
        "cancel_requested": (
            "Остановка запрошена. Текущая операция завершится в ближайшей "
            "безопасной точке."
        ),
        "batch_cancelled": (
            "Очередь остановлена пользователем; готовые результаты и входные "
            "файлы сохранены."
        ),
    },
    "uk": {
        "watermark_removal_label": "Видаляти водяні знаки",
        "watermark_removal_info": (
            "Увімкнено за замовчуванням. Вимкніть, щоб масштабувати вибрані "
            "оригінальні відео безпосередньо за допомогою NVIDIA Video Super "
            "Resolution. Режим лише масштабування не змінює оригінальні файли "
            "та зберігає окремі похідні "
            "`<початкове-ім’я>_upscaled`."
        ),
        "processing_action_required": (
            "Увімкніть видалення водяних знаків або виберіть NVIDIA Video "
            "Super Resolution."
        ),
        "runtime_upscale_only": (
            "**Прискорення:** {device} | Видалення водяних знаків: вимкнено | "
            "Режим лише масштабування"
        ),
        "postprocess_label": "Додаткова обробка",
        "postprocess_info": (
            "NVIDIA Video Super Resolution створює окремі похідні з втратами, "
            "зберігаючи співвідношення сторін. Коли видалення водяних знаків "
            "увімкнено, масштабування виконується після очищення й кожен "
            "початковий файл `*_clean` зберігається. Коли видалення вимкнено, "
            "вибрані оригінальні відео масштабуються безпосередньо та "
            "залишаються без змін. Під час першого використання закріплене "
            "середовище NVIDIA VFX завантажується лише після прийняття окремих "
            "умов NVIDIA."
        ),
        "postprocess_none": "Немає — не масштабувати",
        "postprocess_nvidia": (
            "NVIDIA Video Super Resolution — масштабувати вибрані відео (CUDA)"
        ),
        "nvidia_target_label": "Цільовий розмір NVIDIA",
        "nvidia_target_info": (
            "Виберіть FHD, QHD або UHD зі збереженням пропорцій чи точний "
            "масштаб. NVIDIA VFX підтримує збільшення до 4x."
        ),
        "nvidia_target_fhd": "FHD — вписати в 1920×1080",
        "nvidia_target_qhd": "QHD — вписати в 2560×1440",
        "nvidia_target_uhd": "UHD — вписати в 3840×2160 (типово)",
        "nvidia_target_scale_1_5x": "1,5x",
        "nvidia_target_scale_2x": "2x",
        "nvidia_target_scale_3x": "3x",
        "nvidia_target_scale_4x": "4x (максимум)",
        "nvidia_quality_label": "Якість NVIDIA",
        "nvidia_quality_info": (
            "«Чисте — високе» рекомендовано для чистого відео. «Чисте — "
            "ультра» надає перевагу деталям; «Стиснене» пригнічує артефакти."
        ),
        "nvidia_quality_clean_high": "Чисте — високе (рекомендовано)",
        "nvidia_quality_clean_ultra": "Чисте — ультра (максимум деталей)",
        "nvidia_quality_compressed": "Стиснене — пригнічення артефактів",
        "nvidia_terms_accept_label": (
            "Я приймаю NVIDIA Software License Agreement, AI Product Terms "
            "і Open Model License для цього додаткового завантаження"
        ),
        "nvidia_terms_accept_info": (
            "Потрібно до першого запуску. Закріплений пакет NVIDIA VFX 0.1.0.1 "
            "(близько 468 МіБ завантаження та 793 МіБ після встановлення) "
            "зберігається лише в user_data й не входить до portable ZIP. "
            "Ознайомтеся з [NVIDIA Software License Agreement]"
            "(https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "nvidia-software-license-agreement/), [AI Product Terms]"
            "(https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "product-specific-terms-for-ai-products/) і [Open Model License]"
            "(https://www.nvidia.com/en-us/agreements/enterprise-software/"
            "nvidia-open-model-license/)."
        ),
        "nvidia_terms_accept_error": (
            "Прийміть окремі умови NVIDIA перед установленням або запуском "
            "NVIDIA Video Super Resolution."
        ),
        "runtime_postprocess": " | Додаткова обробка: {postprocess}",
        "postprocess_none_status": "немає",
        "postprocess_nvidia_ready": (
            "NVIDIA Video Super Resolution готовий"
        ),
        "postprocess_nvidia_first_use": (
            "Для NVIDIA Video Super Resolution потрібне перше завантаження середовища"
        ),
        "postprocess_nvidia_unavailable": (
            "NVIDIA Video Super Resolution недоступний "
            "(потрібні Windows x64, portable CPython 3.12 і NVIDIA CUDA)"
        ),
        "phase_release_cleaner": "Вивантаження моделей видалення водяного знака",
        "phase_prepare_upscaler": "Підготовка NVIDIA Video Super Resolution",
        "phase_upscale": "Масштабування за допомогою NVIDIA Video Super Resolution",
        "upscale_phase_start": (
            "NVIDIA Video Super Resolution запускається для {total} придатних "
            "відео. Усі вхідні файли залишаться без змін."
        ),
        "upscale_only_phase_start": (
            "Видалення водяних знаків вимкнено. NVIDIA Video Super Resolution "
            "запускається для {total} придатних оригінальних відео. Оригінальні "
            "файли залишаться без змін."
        ),
        "item_upscale_complete": (
            "Масштабовано {index}/{total}: {output}. "
            "Вхідний файл збережено."
        ),
        "item_upscale_failed": (
            "Помилка масштабування {index}/{total}: {name}: {error}. "
            "Вхідний файл збережено."
        ),
        "upscale_setup_failed": (
            "Не вдалося запустити NVIDIA Video Super Resolution: {error}. "
            "Усі вхідні файли залишаться без змін."
        ),
        "batch_upscale_summary": (
            "NVIDIA Video Super Resolution створив {completed} із {total} "
            "придатних версій."
        ),
        "batch_upscale_failures": "Помилок NVIDIA: {count}: {details}",
        "upscale_skipped_resolution": (
            "{name}: пропущено при {width}x{height}; обрана ціль не збільшить "
            "відео без зменшення; вхідний файл збережено"
        ),
        "upscale_skipped_vfr": (
            "{name}: пропущено через імовірну змінну частоту кадрів; "
            "вхідний файл збережено"
        ),
        "upscale_skipped_hdr": (
            "{name}: пропущено, бо перша версія шляху NVIDIA приймає лише "
            "SDR 8-біт; вхідний файл збережено"
        ),
        "upscale_skipped_rotation": (
            "{name}: пропущено через метадані обертання/матриці відображення; "
            "вхідний файл збережено"
        ),
        "upscale_skipped_sar": (
            "{name}: пропущено через неквадратні пікселі ({sar}); "
            "вхідний файл збережено"
        ),
        "upscale_mux_warning": (
            "{name}: масштабування завершено з попередженням про збереження "
            "потоків: {details}"
        ),
        "stop_button": "Зупинити поточну чергу",
        "cancel_requested": (
            "Запит на зупинку прийнято. Поточна операція зупиниться в найближчій "
            "безпечній точці."
        ),
        "batch_cancelled": (
            "Чергу зупинено користувачем; готові результати та вхідні файли "
            "збережено."
        ),
    },
    "de": {
        "watermark_removal_label": "Wasserzeichen entfernen",
        "watermark_removal_info": (
            "Standardmäßig aktiviert. Deaktivieren Sie diese Option, um die "
            "ausgewählten Originalvideos direkt mit NVIDIA Video Super "
            "Resolution hochzuskalieren. Der reine Hochskalierungsmodus lässt "
            "jede Quelldatei unverändert und speichert eine separate Ableitung "
            "`<Originalname>_upscaled`."
        ),
        "processing_action_required": (
            "Aktivieren Sie die Wasserzeichenentfernung oder wählen Sie NVIDIA "
            "Video Super Resolution."
        ),
        "runtime_upscale_only": (
            "**Beschleunigung:** {device} | Wasserzeichenentfernung: aus | "
            "Reiner Hochskalierungsmodus"
        ),
        "postprocess_label": "Optionale Nachbearbeitung",
        "postprocess_info": (
            "NVIDIA Video Super Resolution erstellt separate "
            "verlustbehaftete Ableitungen unter Beibehaltung des "
            "Seitenverhältnisses. Bei aktivierter Wasserzeichenentfernung "
            "erfolgt die Hochskalierung nach der Bereinigung und jede native "
            "`*_clean`-Datei bleibt erhalten. Bei deaktivierter Entfernung "
            "werden die ausgewählten Originalvideos direkt hochskaliert und "
            "bleiben unverändert. Beim ersten Einsatz wird die festgeschriebene "
            "NVIDIA-VFX-Laufzeit erst nach Zustimmung zu den separaten "
            "NVIDIA-Bedingungen geladen."
        ),
        "postprocess_none": "Keine — nicht hochskalieren",
        "postprocess_nvidia": (
            "NVIDIA Video Super Resolution — ausgewählte Videos hochskalieren (CUDA)"
        ),
        "nvidia_target_label": "NVIDIA-Zielgröße",
        "nvidia_target_info": (
            "Wählen Sie FHD, QHD oder UHD mit erhaltenem Seitenverhältnis oder "
            "einen festen Faktor. NVIDIA VFX unterstützt bis zu 4x."
        ),
        "nvidia_target_fhd": "FHD — in 1920×1080 einpassen",
        "nvidia_target_qhd": "QHD — in 2560×1440 einpassen",
        "nvidia_target_uhd": "UHD — in 3840×2160 einpassen (Standard)",
        "nvidia_target_scale_1_5x": "1,5x",
        "nvidia_target_scale_2x": "2x",
        "nvidia_target_scale_3x": "3x",
        "nvidia_target_scale_4x": "4x (Maximum)",
        "nvidia_quality_label": "NVIDIA-Qualität",
        "nvidia_quality_info": (
            "Sauber Hoch ist der Standard für sauberes Video. Sauber Ultra "
            "bevorzugt Details; Komprimiert unterdrückt Artefakte."
        ),
        "nvidia_quality_clean_high": "Sauber Hoch — empfohlen",
        "nvidia_quality_clean_ultra": "Sauber Ultra — maximale Details",
        "nvidia_quality_compressed": "Komprimiert — Artefakte unterdrücken",
        "nvidia_terms_accept_label": (
            "Ich akzeptiere die NVIDIA Software License Agreement, AI Product "
            "Terms und Open Model License für diesen optionalen Download"
        ),
        "nvidia_terms_accept_info": (
            "Vor der ersten Nutzung erforderlich. Das festgeschriebene "
            "NVIDIA-VFX-0.1.0.1-Paket (etwa 468 MiB Download; 793 MiB "
            "installiert) wird nur unter user_data gespeichert und ist in "
            "keinem portablen ZIP enthalten. Lesen Sie das [NVIDIA Software "
            "License Agreement](https://www.nvidia.com/en-us/agreements/"
            "enterprise-software/nvidia-software-license-agreement/), die "
            "[AI Product Terms](https://www.nvidia.com/en-us/agreements/"
            "enterprise-software/product-specific-terms-for-ai-products/) und "
            "die [Open Model License](https://www.nvidia.com/en-us/agreements/"
            "enterprise-software/nvidia-open-model-license/)."
        ),
        "nvidia_terms_accept_error": (
            "Akzeptieren Sie die separaten NVIDIA-Bedingungen, bevor NVIDIA "
            "Video Super Resolution installiert oder verwendet wird."
        ),
        "runtime_postprocess": " | Nachbearbeitung: {postprocess}",
        "postprocess_none_status": "keine",
        "postprocess_nvidia_ready": (
            "NVIDIA Video Super Resolution ist bereit"
        ),
        "postprocess_nvidia_first_use": (
            "NVIDIA Video Super Resolution benötigt den erstmaligen Laufzeit-Download"
        ),
        "postprocess_nvidia_unavailable": (
            "NVIDIA Video Super Resolution nicht verfügbar "
            "(Windows x64, portables CPython 3.12 und NVIDIA CUDA erforderlich)"
        ),
        "phase_release_cleaner": "Modelle zur Wasserzeichenentfernung entladen",
        "phase_prepare_upscaler": "NVIDIA Video Super Resolution vorbereiten",
        "phase_upscale": "Mit NVIDIA Video Super Resolution skalieren",
        "upscale_phase_start": (
            "NVIDIA Video Super Resolution startet für {total} geeignete "
            "Videos. Alle Eingabedateien bleiben unverändert."
        ),
        "upscale_only_phase_start": (
            "Die Wasserzeichenentfernung ist ausgeschaltet. NVIDIA Video Super "
            "Resolution startet für {total} geeignete Originalvideos. Die "
            "Quelldateien bleiben unverändert."
        ),
        "item_upscale_complete": (
            "Skaliert {index}/{total}: {output}. "
            "Die Eingabedatei bleibt erhalten."
        ),
        "item_upscale_failed": (
            "Skalierung fehlgeschlagen {index}/{total}: {name}: {error}. "
            "Die Eingabedatei bleibt erhalten."
        ),
        "upscale_setup_failed": (
            "NVIDIA Video Super Resolution konnte nicht gestartet werden: {error}. "
            "Alle Eingabedateien bleiben unverändert."
        ),
        "batch_upscale_summary": (
            "NVIDIA Video Super Resolution erstellte {completed} von {total} "
            "geeigneten Ableitungen."
        ),
        "batch_upscale_failures": "NVIDIA-Fehler {count}: {details}",
        "upscale_skipped_resolution": (
            "{name}: bei {width}x{height} übersprungen; das gewählte Ziel würde "
            "es nicht ohne Verkleinerung vergrößern; die Eingabedatei bleibt "
            "erhalten"
        ),
        "upscale_skipped_vfr": (
            "{name}: wegen vermutlich variabler Bildrate übersprungen; "
            "die Eingabedatei wurde behalten"
        ),
        "upscale_skipped_hdr": (
            "{name}: übersprungen, weil der erste NVIDIA-Pfad nur SDR mit "
            "8 Bit akzeptiert; die Eingabedatei wurde behalten"
        ),
        "upscale_skipped_rotation": (
            "{name}: wegen Rotations-/Display-Matrix-Metadaten übersprungen; "
            "die Eingabedatei wurde behalten"
        ),
        "upscale_skipped_sar": (
            "{name}: wegen nichtquadratischer Pixel ({sar}) übersprungen; "
            "die Eingabedatei wurde behalten"
        ),
        "upscale_mux_warning": (
            "{name}: Skalierung mit Warnung zur Stream-Erhaltung "
            "abgeschlossen: {details}"
        ),
        "stop_button": "Aktuellen Stapel stoppen",
        "cancel_requested": (
            "Stopp angefordert. Der laufende Vorgang endet am nächsten "
            "sicheren Punkt."
        ),
        "batch_cancelled": (
            "Stapel vom Benutzer gestoppt; fertige Ausgaben und Eingabedateien "
            "wurden behalten."
        ),
    },
    "cho": {
        "watermark_removal_label": "Watermark a̱ kashuffi",
        "watermark_removal_info": (
            "Default ma̱ on. Ilʋppa a̱ off chi̱ ka, source video atokoli yʋt "
            "NVIDIA Video Super Resolution isht direct upscale. Upscale-only "
            "mode yʋt source file a̱ ik hilachi kiyo, micha separate "
            "`<original-name>_upscaled` derivative a̱ ilatoba."
        ),
        "processing_action_required": (
            "Watermark removal a̱ on chi̱, keyu ho̱ NVIDIA Video Super "
            "Resolution a̱ atokoli."
        ),
        "runtime_upscale_only": (
            "**Pʋlhki:** {device} | Watermark removal: off | Upscale-only mode"
        ),
        "postprocess_label": "Optional post-process",
        "postprocess_info": (
            "NVIDIA Video Super Resolution yʋt aspect ratio a̱ kanchi micha "
            "separate lossy upscaled derivative pisa. Watermark removal yʋt "
            "on ka, cleaning ʋno upscale micha native `*_clean` file moma a̱ "
            "kanchi. Removal yʋt off ka, source video atokoli a̱ direct "
            "upscale micha ik hilachi kiyo. First use ma̱ NVIDIA terms a̱ "
            "accept tukosh pinned NVIDIA VFX runtime download."
        ),
        "postprocess_none": "Kiyo — upscale kiyo",
        "postprocess_nvidia": (
            "NVIDIA Video Super Resolution — video atokoli a̱ upscale (CUDA)"
        ),
        "nvidia_target_label": "NVIDIA upscale target",
        "nvidia_target_info": (
            "Aspect ratio a̱ kanchi FHD, QHD, UHD, keyu ho̱ scale factor "
            "isht pisa. NVIDIA VFX yʋt 4x chito."
        ),
        "nvidia_target_fhd": "FHD — 1920×1080 anu̱ka fit",
        "nvidia_target_qhd": "QHD — 2560×1440 anu̱ka fit",
        "nvidia_target_uhd": "UHD — 3840×2160 anu̱ka fit (default)",
        "nvidia_target_scale_1_5x": "1.5x",
        "nvidia_target_scale_2x": "2x",
        "nvidia_target_scale_3x": "3x",
        "nvidia_target_scale_4x": "4x (chito)",
        "nvidia_quality_label": "NVIDIA quality",
        "nvidia_quality_info": (
            "Clean High yʋt clean video isht default. Clean Ultra yʋt detail "
            "lawa; Compressed yʋt artifact a̱ kobafa."
        ),
        "nvidia_quality_clean_high": "Clean High — recommended",
        "nvidia_quality_clean_ultra": "Clean Ultra — detail lawa",
        "nvidia_quality_compressed": "Compressed — artifact a̱ kobafa",
        "nvidia_terms_accept_label": (
            "Optional download ilʋppa isht NVIDIA Software License Agreement, "
            "AI Product Terms, micha Open Model License a̱ sa accept"
        ),
        "nvidia_terms_accept_info": (
            "First use ʋmmona poiyohmi. Pinned NVIDIA VFX 0.1.0.1 wheel "
            "(~468 MiB download; ~793 MiB installed) yʋt user_data ʋlla "
            "kanchi; portable ZIP anu̱ka iksho. [NVIDIA Software License "
            "Agreement](https://www.nvidia.com/en-us/agreements/"
            "enterprise-software/nvidia-software-license-agreement/), [AI "
            "Product Terms](https://www.nvidia.com/en-us/agreements/"
            "enterprise-software/product-specific-terms-for-ai-products/), "
            "micha [Open Model License](https://www.nvidia.com/en-us/"
            "agreements/enterprise-software/nvidia-open-model-license/) a̱ "
            "review."
        ),
        "nvidia_terms_accept_error": (
            "NVIDIA Video Super Resolution install keyu ho̱ use ʋmmona, "
            "NVIDIA terms a̱ accept."
        ),
        "runtime_postprocess": " | Post-process: {postprocess}",
        "postprocess_none_status": "kiyo",
        "postprocess_nvidia_ready": (
            "NVIDIA Video Super Resolution achukma"
        ),
        "postprocess_nvidia_first_use": (
            "NVIDIA Video Super Resolution first-use runtime download a̱ poiyohmi"
        ),
        "postprocess_nvidia_unavailable": (
            "NVIDIA Video Super Resolution ik achukmo "
            "(Windows x64, portable CPython 3.12, NVIDIA CUDA a̱ poiyohmi)"
        ),
        "phase_release_cleaner": "Watermark-removal model moma release",
        "phase_prepare_upscaler": "NVIDIA Video Super Resolution isht hoponi",
        "phase_upscale": "NVIDIA Video Super Resolution isht upscale",
        "upscale_phase_start": (
            "NVIDIA Video Super Resolution yʋt eligible video {total} isht ia. "
            "Input file moma yʋt ik hilachi kiyo."
        ),
        "upscale_only_phase_start": (
            "Watermark removal yʋt off. NVIDIA Video Super Resolution yʋt "
            "eligible source video {total} isht ia. Original file yʋt ik "
            "hilachi kiyo."
        ),
        "item_upscale_complete": (
            "Upscale {index}/{total} isht taloa: {output}. "
            "Input file a̱ kanchi."
        ),
        "item_upscale_failed": (
            "Upscale {index}/{total} ik asha: {name}: {error}. "
            "Input file a̱ kanchi."
        ),
        "upscale_setup_failed": (
            "NVIDIA Video Super Resolution ik ia: {error}. "
            "Input file moma yʋt ik hilachi kiyo."
        ),
        "batch_upscale_summary": (
            "NVIDIA Video Super Resolution yʋt eligible derivative "
            "{completed}/{total} ikbi."
        ),
        "batch_upscale_failures": "NVIDIA ik asha {count}: {details}",
        "upscale_skipped_resolution": (
            "{name}: {width}x{height} ʋba, yʋt skip; selected target yʋt "
            "downscale keyu ka ik upscali hinla; input file a̱ kanchi"
        ),
        "upscale_skipped_vfr": (
            "{name}: variable frame rate achi ka skip; input file a̱ kanchi"
        ),
        "upscale_skipped_hdr": (
            "{name}: NVIDIA path yʋt SDR 8-bit ʋlla accept ka skip; input "
            "file a̱ kanchi"
        ),
        "upscale_skipped_rotation": (
            "{name}: rotation/display-matrix metadata hosh skip; input file "
            "a̱ kanchi"
        ),
        "upscale_skipped_sar": (
            "{name}: pixel square iksho ({sar}) ka skip; input file a̱ kanchi"
        ),
        "upscale_mux_warning": (
            "{name}: upscale isht taloa, stream kanchi warning: {details}"
        ),
        "stop_button": "Batch yʋt isht kobafa",
        "cancel_requested": (
            "Kobafa a̱ bínni. Current work yʋt safe point ma̱ kobafa."
        ),
        "batch_cancelled": (
            "User yʋt batch kobafa; completed output micha input file yʋt "
            "kanchi."
        ),
    },
}

for _language, _strings in _POSTPROCESS_TRANSLATIONS.items():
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
