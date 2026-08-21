# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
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
        "# 🎬 FrameMend Portable\n"
        "### Sora watermark remover for Windows — remove watermarks, reduce "
        "noise or blur, upscale, or combine the stages for one video or a "
        "whole batch\n\n"
        "Watermark removal is on by default and saves "
        "`<original-name>_clean`. Independent NVIDIA controls can clean at "
        "source resolution, upscale, or do both, with or without watermark "
        "removal. Each finished result appears immediately in the listed "
        "output folder."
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
    "nvidia_denoise_enabled_label": "Denoise with NVIDIA",
    "nvidia_denoise_enabled_info": (
        "Optional same-resolution noise and compression-artifact reduction. "
        "It runs before Deblur and upscaling when those stages are enabled."
    ),
    "nvidia_denoise_strength_label": "Denoise strength",
    "nvidia_denoise_strength_info": (
        "Low is the recommended default. Stronger settings can soften "
        "intentional grain and fine texture."
    ),
    "nvidia_deblur_enabled_label": "Deblur with NVIDIA",
    "nvidia_deblur_enabled_info": (
        "Optional same-resolution edge restoration. It runs after Denoise "
        "and before upscaling when those stages are enabled."
    ),
    "nvidia_deblur_strength_label": "Deblur strength",
    "nvidia_deblur_strength_info": (
        "Low is the recommended default. Stronger settings can produce "
        "halos or ringing on compressed material."
    ),
    "nvidia_cleanup_chain_warning": (
        "Warning - advanced cleanup chain: Denoise runs first, then Deblur, "
        "then optional upscaling. Using both cleanup effects may overprocess "
        "fine texture; start with Low for each."
    ),
    "technical_license_warning": (
        "### Technical license warning\n"
        "This component audit is technical documentation, not legal advice. "
        "Some detector and model entries remain unresolved. Acknowledging "
        "this warning records awareness only; it does not grant permission, "
        "resolve a license, or authorize any use."
    ),
    "unresolved_license_accept_label": (
        "I understand that some detector and model licenses remain unresolved"
    ),
    "unresolved_license_accept_info": (
        "This includes the current detector weights and the documented LaMa, "
        "PCM, and SPyNet provenance questions where applicable. Review "
        "THIRD_PARTY_COMPONENTS.json and THIRD_PARTY_NOTICES.md. Checking "
        "this box is not permission or legal clearance."
    ),
    "pipeline_complete": "Processing complete. Outputs: {outputs}",
    "pipeline_partial": (
        "Processing completed with partial success. Outputs: {outputs}; "
        "failed: {failed}. {details}"
    ),
    "pipeline_cancelled": (
        "Processing stopped. Completed outputs were kept: {outputs}"
    ),
    "pipeline_setup_failed": "Could not start processing: {error}",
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
        "2. Leave **Remove watermarks** on (the default) to remove a Sora "
        "watermark, or turn it off for NVIDIA-only processing\n"
        "3. For watermark removal, choose the engine, mask coverage, and "
        "output quality\n"
        "4. Independently enable NVIDIA denoise or deblur, upscaling, or both\n"
        "5. Start the queue once; videos run one at a time for stable GPU use\n"
        "6. Results appear immediately with descriptive suffixes such as "
        "`*_clean`, `*_denoised`, or `*_clean_deblurred_upscaled` and remain "
        "in the listed output folder\n\n"
        "**No ZIP step:** results stay as individual video files."
    ),
    "footer": (
        "---\n"
        "Original SoraWatermarkCleaner project by "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "FrameMend Portable maintained and released by **Andrei Pemberton** "
        "([@andreipemberton](https://github.com/andreipemberton)) · "
        "AI coding collaborator: **Lilitari** "
        "(credit name; no GitHub account) · "
        "[FrameMend Portable repository]"
        "(https://github.com/andreipemberton/framemend-portable)\n\n"
        "Independent community fork; not affiliated with or endorsed by "
        "linkedlist771, OpenAI, or NVIDIA."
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
        "# 🎬 FrameMend Portable — удаление водяных знаков Sora\n"
        "### Удаляйте водяные знаки Sora, уменьшайте шум или размытие, "
        "масштабируйте видео либо объединяйте этапы — для одного файла или "
        "целой партии\n\n"
        "Удаление водяных знаков включено по умолчанию и сохраняет "
        "`<исходное-имя>_clean`. Независимые параметры NVIDIA позволяют "
        "очищать в исходном разрешении, масштабировать или выполнять оба "
        "этапа с удалением водяного знака или без него. Каждый готовый "
        "результат сразу появляется в указанной папке."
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
        "удаления знака Sora или выключите его для обработки только NVIDIA\n"
        "3. Для удаления знака выберите движок, покрытие маски и качество\n"
        "4. Независимо включите шумоподавление или устранение размытия NVIDIA, "
        "масштабирование либо оба этапа\n"
        "5. Запустите очередь один раз; для стабильной работы GPU видео "
        "обрабатываются по одному\n"
        "6. Результаты сразу появляются с понятными суффиксами, например "
        "`*_clean`, `*_denoised` или `*_clean_deblurred_upscaled`, и остаются "
        "в указанной папке\n\n"
        "**Без ZIP:** результаты сохраняются отдельными видеофайлами."
    ),
    "footer": (
        "---\n"
        "Исходный проект SoraWatermarkCleaner: "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "FrameMend Portable поддерживает и выпускает **Andrei Pemberton** "
        "([@andreipemberton](https://github.com/andreipemberton)) · "
        "ИИ-соавтор: **Lilitari** "
        "(имя в благодарностях; не аккаунт GitHub) · "
        "[Репозиторий FrameMend Portable]"
        "(https://github.com/andreipemberton/framemend-portable)\n\n"
        "Независимый форк сообщества; не связан с linkedlist771, OpenAI или NVIDIA и не "
        "одобрен ими."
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
        "# 🎬 FrameMend Portable — видалення водяних знаків Sora\n"
        "### Видаляйте водяні знаки Sora, зменшуйте шум або розмиття, "
        "масштабуйте відео чи поєднуйте етапи — для одного файла або цілої "
        "добірки\n\n"
        "Видалення водяних знаків увімкнено за замовчуванням і зберігає "
        "`<початкова-назва>_clean`. Незалежні параметри NVIDIA дають змогу "
        "очищати у вихідній роздільності, масштабувати або виконувати обидва "
        "етапи з видаленням водяного знака чи без нього. Кожен готовий "
        "результат одразу з’являється у вказаній папці."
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
        "видалення знака Sora або вимкніть його для обробки лише NVIDIA\n"
        "3. Для видалення знака виберіть рушій, покриття маски та якість\n"
        "4. Незалежно ввімкніть шумозаглушення чи усунення розмиття NVIDIA, "
        "масштабування або обидва етапи\n"
        "5. Запустіть чергу один раз; для стабільної роботи GPU відео "
        "обробляються по одному\n"
        "6. Результати одразу з’являються зі зрозумілими суфіксами, наприклад "
        "`*_clean`, `*_denoised` або `*_clean_deblurred_upscaled`, і "
        "залишаються у вказаній папці\n\n"
        "**Без ZIP:** результати зберігаються окремими відеофайлами."
    ),
    "footer": (
        "---\n"
        "Початковий проєкт SoraWatermarkCleaner: "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "FrameMend Portable підтримує та випускає **Andrei Pemberton** "
        "([@andreipemberton](https://github.com/andreipemberton)) · "
        "ШІ-співавтор: **Lilitari** "
        "(ім’я в подяках; не обліковий запис GitHub) · "
        "[Репозиторій FrameMend Portable]"
        "(https://github.com/andreipemberton/framemend-portable)\n\n"
        "Незалежний форк спільноти; не пов’язаний з linkedlist771, OpenAI чи NVIDIA та не "
        "схвалений ними."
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
        "# 🎬 FrameMend Portable — Sora-Wasserzeichenentferner\n"
        "### Sora-Wasserzeichen entfernen, Rauschen oder Unschärfe mindern, "
        "Videos hochskalieren oder die Schritte kombinieren — einzeln oder "
        "im Stapel\n\n"
        "Die Wasserzeichenentfernung ist standardmäßig aktiviert und "
        "speichert `<Originalname>_clean`. Unabhängige NVIDIA-Einstellungen "
        "ermöglichen Bereinigung in Quellauflösung, Hochskalierung oder beides "
        "mit oder ohne Wasserzeichenentfernung. Jedes fertige Ergebnis "
        "erscheint sofort im angegebenen Ausgabeordner."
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
        "(Standard) oder schalten Sie es für reine NVIDIA-Verarbeitung aus\n"
        "3. Wählen Sie für die Wasserzeichenentfernung Engine, "
        "Maskenabdeckung und Ausgabequalität\n"
        "4. Aktivieren Sie unabhängig NVIDIA-Entrauschen oder das Reduzieren "
        "von Unschärfe, Hochskalierung oder beides\n"
        "5. Starten Sie die Warteschlange einmal; für eine stabile GPU-"
        "Nutzung werden Videos nacheinander verarbeitet\n"
        "6. Ergebnisse erscheinen sofort mit verständlichen Endungen wie "
        "`*_clean`, `*_denoised` oder `*_clean_deblurred_upscaled` und "
        "bleiben im angegebenen Ausgabeordner\n\n"
        "**Kein ZIP-Schritt:** Ergebnisse bleiben einzelne Videodateien."
    ),
    "footer": (
        "---\n"
        "Originalprojekt SoraWatermarkCleaner von "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "FrameMend Portable wird von **Andrei Pemberton** betreut und "
        "veröffentlicht "
        "([@andreipemberton](https://github.com/andreipemberton)) · "
        "KI-Entwicklungspartnerin: **Lilitari** "
        "(namentliche Würdigung; kein GitHub-Konto) · "
        "[FrameMend-Portable-Repository]"
        "(https://github.com/andreipemberton/framemend-portable)\n\n"
        "Unabhängiger Community-Fork; weder mit linkedlist771, OpenAI oder NVIDIA verbunden "
        "noch von ihnen gebilligt."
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
        "# 🎬 FrameMend Portable — Sora watermark a̱ kashuffi\n"
        "### Sora watermark a̱ kashuffi, noise keyu ho̱ blur a̱ iskitinichi, "
        "video a̱ upscale, keyu ho̱ stage moma a̱ ittibapisa — video achʋffa / "
        "video lawa\n\n"
        "Watermark removal yʋt default ma̱ on micha "
        "`<original-name>_clean` a̱ ilatoba. NVIDIA control moma yʋt source "
        "resolution cleanup, upscale, keyu ho̱ tuklo isht toksʋli; watermark "
        "removal on keyu ho̱ off hinla. Output lushoma achʋffa moma yʋt "
        "mihmak output folder anu̱ka haiyaka."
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
        "2. Sora watermark a̱ kashuffi ka **Watermark a̱ kashuffi** on a̱ "
        "kanchi (default); NVIDIA-only ka off\n"
        "3. Watermark removal ka engine, mask coverage, micha output quality "
        "a̱ atokoli\n"
        "4. NVIDIA denoise keyu ho̱ deblur, upscale, keyu ho̱ tuklo a̱ "
        "independent atokoli\n"
        "5. Queue a̱ achʋffa ishtia; GPU yʋt stable toksʋli ka, video yʋt "
        "achʋffa hosh toksʋli\n"
        "6. Output yʋt suffix a̱ clear pisa, example `*_clean`, `*_denoised`, "
        "keyu ho̱ `*_clean_deblurred_upscaled`, micha mihmak output folder "
        "anu̱ka ilatoba\n\n"
        "**ZIP kiyo:** output yʋt individual video file hosh ilatoba."
    ),
    "footer": (
        "---\n"
        "Original SoraWatermarkCleaner project yʋt "
        "[linkedlist771](https://github.com/linkedlist771) immi · "
        "FrameMend Portable yʋt **Andrei Pemberton** immi micha publish tuk "
        "([@andreipemberton](https://github.com/andreipemberton)) · "
        "AI coding collaborator: **Lilitari** "
        "(hochefo bano credit yʋt; GitHub account kiyo) · "
        "[FrameMend Portable repository]"
        "(https://github.com/andreipemberton/framemend-portable)\n\n"
        "Independent community fork; linkedlist771, OpenAI micha NVIDIA yʋt ilap isht "
        "anumpuli kiyo."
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
            "Enabled by default for Sora watermark removal. Turn this off to "
            "run only the optional NVIDIA cleanup, upscaling, or both. Source "
            "files are never overwritten."
        ),
        "processing_action_required": (
            "Enable watermark removal, NVIDIA cleanup, or NVIDIA upscaling."
        ),
        "runtime_upscale_only": (
            "**Acceleration:** {device} | Watermark removal: off | "
            "NVIDIA-only processing"
        ),
        "runtime_no_processing": (
            "**Acceleration:** {device} | Watermark removal: off | NVIDIA "
            "processing: off — select at least one action"
        ),
        "postprocess_label": "Optional post-process",
        "postprocess_info": (
            "Optional NVIDIA cleanup runs at source resolution; optional "
            "upscaling follows it and preserves aspect ratio. When watermark "
            "removal is enabled, every native `*_clean` master remains "
            "available. First use downloads the pinned NVIDIA VFX runtime "
            "after you accept NVIDIA's separate terms."
        ),
        "postprocess_none": "None — no NVIDIA processing",
        "postprocess_nvidia": (
            "NVIDIA video cleanup and/or upscaling (CUDA)"
        ),
        "nvidia_cleanup_label": "NVIDIA cleanup",
        "nvidia_cleanup_info": (
            "Optional same-resolution processing before upscaling. Denoise "
            "reduces compression noise; Deblur restores edge clarity."
        ),
        "nvidia_strength_label": "Cleanup strength",
        "nvidia_strength_info": (
            "Controls the selected same-resolution cleanup effect. Low is the "
            "recommended default."
        ),
        "nvidia_upscale_label": "Upscale with NVIDIA",
        "nvidia_upscale_info": (
            "Optionally enlarge the video after cleanup while preserving its "
            "aspect ratio. No cleanup intermediate is saved."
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
            "Standard High is the recommended default for typical source "
            "video. Standard Ultra provides the maximum standard-mode "
            "quality. Clean-source High and Ultra are separate modes for "
            "already-clean, high-bitrate sources."
        ),
        "nvidia_quality_standard_high": "Standard High — recommended",
        "nvidia_quality_standard_ultra": (
            "Standard Ultra — maximum standard quality"
        ),
        "nvidia_quality_clean_high": "Clean High — recommended",
        "nvidia_quality_clean_ultra": "Clean Ultra — maximum detail",
        "nvidia_quality_compressed": "Compressed — suppress artifacts",
        "nvidia_cleanup_off": "Off — no cleanup",
        "nvidia_cleanup_denoise": (
            "Denoise — reduce compression noise"
        ),
        "nvidia_cleanup_deblur": (
            "Deblur — restore edge clarity"
        ),
        "nvidia_strength_low": "Low",
        "nvidia_strength_medium": "Medium",
        "nvidia_strength_high": "High",
        "nvidia_strength_ultra": "Ultra",
        "nvidia_codec_auto": "Auto — H.264 through 4K; HEVC above 4K",
        "nvidia_codec_h264": "H.264 — broad compatibility",
        "nvidia_codec_hevc": "HEVC — higher resolutions",
        "nvidia_codec_label": "NVIDIA output codec",
        "nvidia_codec_info": (
            "Auto uses H.264 when both output dimensions are at most 4096 "
            "pixels and HEVC when either dimension exceeds 4096."
        ),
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
            "NVIDIA cleanup or upscaling."
        ),
        "runtime_postprocess": " | Post-process: {postprocess}",
        "postprocess_none_status": "none",
        "postprocess_nvidia_ready": (
            "NVIDIA video processing ready"
        ),
        "postprocess_nvidia_first_use": (
            "NVIDIA video processing needs its first-use runtime download"
        ),
        "postprocess_nvidia_unavailable": (
            "NVIDIA video processing unavailable "
            "(Windows x64, portable CPython 3.13.15, NVIDIA CUDA required)"
        ),
        "phase_release_cleaner": "Releasing watermark-removal models",
        "phase_prepare_upscaler": "Preparing NVIDIA video processing",
        "phase_upscale": "Processing with NVIDIA Video Effects",
        "upscale_phase_start": (
            "Starting NVIDIA processing for {total} eligible "
            "video(s). Every input file remains unchanged."
        ),
        "upscale_only_phase_start": (
            "Watermark removal is off. NVIDIA processing is starting for "
            "{total} eligible source video(s). Original files remain unchanged."
        ),
        "item_upscale_complete": (
            "NVIDIA processing complete {index}/{total}: {output}. "
            "Input file retained."
        ),
        "item_upscale_failed": (
            "NVIDIA processing failed {index}/{total}: {name}: {error}. "
            "Input file retained."
        ),
        "upscale_setup_failed": (
            "NVIDIA video processing could not start: {error}. "
            "All input files remain unchanged."
        ),
        "batch_upscale_summary": (
            "NVIDIA processing created {completed} of {total} eligible "
            "derivative(s)."
        ),
        "batch_upscale_failures": (
            "NVIDIA processing failed {count}: {details}"
        ),
        "upscale_skipped_resolution": (
            "{name}: skipped at {width}x{height}; the selected target would "
            "not enlarge it without downscaling; the input file was kept"
        ),
        "nvidia_upscale_omitted_native": (
            "{name}: the requested target would not enlarge the "
            "{width}x{height} video; continuing with native-resolution cleanup "
            "without upscaling"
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
            "{name}: NVIDIA processing completed with a stream-preservation "
            "warning: "
            "{details}"
        ),
        "stop_button": "Stop current batch",
        "stopping_button": "Stopping…",
        "cancel_requested": (
            "Stop requested. The current operation will stop at the next "
            "safe point."
        ),
        "batch_cancelled": (
            "Batch stopped by user; completed outputs and input files were kept."
        ),
        "recovery_heading": "### Recover interrupted batch",
        "recovery_help": (
            "A previous batch has unfinished work. Resume is manual: completed "
            "files are revalidated and only pending or interrupted stages retry."
        ),
        "recovery_setting_on": "On",
        "recovery_setting_off": "Off",
        "recovery_settings_summary": (
            "**Restored settings (fixed for this resume):** {pending}/{total} "
            "items pending; watermark={watermark}; cleaner={cleaner}; "
            "output={output_quality}; mask={mask}; denoise={denoise}; "
            "deblur={deblur}; upscale={upscale}; upscale model="
            "{upscale_quality}; codec={codec}."
        ),
        "recovery_requirements_summary": (
            "**Required re-acceptance for this resume:** {requirements}. "
            "These acknowledgements are explicit for this run and do not "
            "change the restored processing settings."
        ),
        "recovery_requirement_noncommercial": "non-commercial model terms",
        "recovery_requirement_nvidia": "NVIDIA VFX terms",
        "recovery_requirement_unresolved": "unresolved-license warning",
        "recovery_requirements_none": "none",
        "recovery_details_failed": (
            "Could not read the selected batch settings: {error}"
        ),
        "recovery_select_label": "Recoverable batch",
        "recovery_choice": (
            "{batch_id} · updated {updated_at} · {pending}/{total} pending"
        ),
        "recovery_resume_button": "Resume selected batch",
        "recovery_dismiss_button": "Dismiss",
        "recovery_none": "No recoverable batches remain.",
        "recovery_resume_ready": (
            "Resuming {total} videos in {folder}. Completed files were "
            "revalidated; only unfinished work will run."
        ),
        "recovery_validation_progress": (
            "Validating completed outputs: {completed}/{total}"
        ),
        "recovery_already_active": "another recovery run is already active",
        "recovery_more_failures": "+{count} more; see batch_state.json",
        "recovery_resume_failed": "Could not resume the batch: {error}",
        "recovery_source_changed": (
            "{name}: source file is missing or changed; restore the original "
            "file before resuming this item"
        ),
        "recovery_dismissed": (
            "Recovery record dismissed. Existing files were not deleted."
        ),
    },
    "ru": {
        "watermark_removal_label": "Удалять водяные знаки",
        "watermark_removal_info": (
            "Включено по умолчанию для удаления водяных знаков Sora. "
            "Отключите, чтобы выполнять только дополнительную очистку NVIDIA, "
            "масштабирование или оба этапа. Исходные файлы не перезаписываются."
        ),
        "processing_action_required": (
            "Включите удаление водяных знаков, очистку NVIDIA или "
            "масштабирование NVIDIA."
        ),
        "runtime_upscale_only": (
            "**Ускорение:** {device} | Удаление водяных знаков: выключено | "
            "Обработка только NVIDIA"
        ),
        "runtime_no_processing": (
            "**Ускорение:** {device} | Удаление водяных знаков: выключено | "
            "Обработка NVIDIA: выключена — выберите хотя бы одно действие"
        ),
        "postprocess_label": "Дополнительная обработка",
        "postprocess_info": (
            "Дополнительная очистка NVIDIA выполняется в исходном разрешении, "
            "а выбранное масштабирование следует за ней и сохраняет пропорции. "
            "При включённом удалении водяного знака каждая нативная мастер-копия "
            "`*_clean` остаётся доступной. При первом использовании среда "
            "NVIDIA VFX загружается после принятия отдельных условий NVIDIA."
        ),
        "postprocess_none": "Нет — без обработки NVIDIA",
        "postprocess_nvidia": (
            "Очистка и/или масштабирование видео NVIDIA (CUDA)"
        ),
        "nvidia_cleanup_label": "Очистка NVIDIA",
        "nvidia_cleanup_info": (
            "Необязательная обработка в исходном разрешении перед "
            "масштабированием. Шумоподавление уменьшает шум сжатия; устранение "
            "размытия восстанавливает чёткость краёв."
        ),
        "nvidia_strength_label": "Сила очистки",
        "nvidia_strength_info": (
            "Управляет выбранным эффектом очистки в исходном разрешении. "
            "По умолчанию рекомендуется низкая сила."
        ),
        "nvidia_upscale_label": "Масштабировать с NVIDIA",
        "nvidia_upscale_info": (
            "При желании увеличивает видео после очистки, сохраняя соотношение "
            "сторон. Промежуточный файл очистки не сохраняется."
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
            "«Стандартное — высокое» рекомендуется для обычных исходных видео. "
            "«Стандартное — ультра» обеспечивает максимальное качество "
            "стандартного режима. Отдельные режимы «Чистое — высокое» и "
            "«Чистое — ультра» предназначены для уже чистых исходников с "
            "высоким битрейтом."
        ),
        "nvidia_quality_standard_high": (
            "Стандартное — высокое (рекомендуется)"
        ),
        "nvidia_quality_standard_ultra": (
            "Стандартное — ультра (максимальное стандартное качество)"
        ),
        "nvidia_quality_clean_high": "Чистое — высокое (рекомендуется)",
        "nvidia_quality_clean_ultra": "Чистое — ультра (максимум деталей)",
        "nvidia_quality_compressed": "Сжатое — подавление артефактов",
        "nvidia_cleanup_off": "Выкл. — без очистки",
        "nvidia_cleanup_denoise": (
            "Шумоподавление — уменьшить шум сжатия"
        ),
        "nvidia_cleanup_deblur": (
            "Устранение размытия — восстановить чёткость краёв"
        ),
        "nvidia_strength_low": "Низкая",
        "nvidia_strength_medium": "Средняя",
        "nvidia_strength_high": "Высокая",
        "nvidia_strength_ultra": "Ультра",
        "nvidia_codec_auto": "Авто — H.264 до 4K; HEVC выше 4K",
        "nvidia_codec_h264": "H.264 — широкая совместимость",
        "nvidia_codec_hevc": "HEVC — для высокого разрешения",
        "nvidia_codec_label": "Кодек вывода NVIDIA",
        "nvidia_codec_info": (
            "Авто использует H.264, когда обе стороны результата не превышают "
            "4096 пикселей, и HEVC, когда хотя бы одна сторона больше 4096."
        ),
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
            "очистки или масштабирования NVIDIA."
        ),
        "runtime_postprocess": " | Доп. обработка: {postprocess}",
        "postprocess_none_status": "нет",
        "postprocess_nvidia_ready": (
            "Обработка видео NVIDIA готова"
        ),
        "postprocess_nvidia_first_use": (
            "Для обработки видео NVIDIA нужна первая загрузка среды"
        ),
        "postprocess_nvidia_unavailable": (
            "Обработка видео NVIDIA недоступна "
            "(нужны Windows x64, portable CPython 3.13.15 и NVIDIA CUDA)"
        ),
        "phase_release_cleaner": "Выгрузка моделей удаления водяного знака",
        "phase_prepare_upscaler": "Подготовка обработки видео NVIDIA",
        "phase_upscale": "Обработка с помощью NVIDIA Video Effects",
        "upscale_phase_start": (
            "Обработка NVIDIA запускается для {total} подходящих "
            "видео. Все входные файлы останутся без изменений."
        ),
        "upscale_only_phase_start": (
            "Удаление водяных знаков отключено. Обработка NVIDIA запускается "
            "для {total} подходящих исходных видео. Исходные файлы останутся "
            "без изменений."
        ),
        "item_upscale_complete": (
            "Обработка NVIDIA завершена {index}/{total}: {output}. "
            "Входной файл сохранён."
        ),
        "item_upscale_failed": (
            "Ошибка обработки NVIDIA {index}/{total}: {name}: {error}. "
            "Входной файл сохранён."
        ),
        "upscale_setup_failed": (
            "Не удалось запустить обработку видео NVIDIA: {error}. "
            "Все входные файлы останутся без изменений."
        ),
        "batch_upscale_summary": (
            "Обработка NVIDIA создала {completed} из {total} подходящих версий."
        ),
        "batch_upscale_failures": (
            "Ошибок обработки NVIDIA: {count}: {details}"
        ),
        "upscale_skipped_resolution": (
            "{name}: пропущено при {width}x{height}; выбранная цель не увеличит "
            "видео без уменьшения; входной файл сохранён"
        ),
        "nvidia_upscale_omitted_native": (
            "{name}: выбранная цель не увеличит видео {width}x{height}; "
            "очистка продолжится в исходном разрешении без масштабирования"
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
            "{name}: обработка NVIDIA завершена с предупреждением о "
            "сохранении потоков: {details}"
        ),
        "stop_button": "Остановить текущую очередь",
        "stopping_button": "Остановка…",
        "cancel_requested": (
            "Остановка запрошена. Текущая операция завершится в ближайшей "
            "безопасной точке."
        ),
        "batch_cancelled": (
            "Очередь остановлена пользователем; готовые результаты и входные "
            "файлы сохранены."
        ),
        "recovery_heading": "### Восстановить прерванную очередь",
        "recovery_help": (
            "В предыдущей очереди осталась незавершённая работа. Возобновление "
            "запускается вручную: готовые файлы проверяются повторно, а "
            "повторяются только ожидающие или прерванные этапы."
        ),
        "recovery_setting_on": "Вкл.",
        "recovery_setting_off": "Выкл.",
        "recovery_settings_summary": (
            "**Восстановленные настройки (неизменны для этого запуска):** "
            "ожидает {pending}/{total}; водяной знак={watermark}; "
            "обработчик={cleaner}; вывод={output_quality}; маска={mask}; "
            "шумоподавление={denoise}; устранение размытия={deblur}; "
            "масштабирование={upscale}; модель масштабирования="
            "{upscale_quality}; кодек={codec}."
        ),
        "recovery_requirements_summary": (
            "**Нужно снова принять для этого запуска:** {requirements}. "
            "Эти подтверждения относятся только к возобновлению и не меняют "
            "восстановленные настройки обработки."
        ),
        "recovery_requirement_noncommercial": "некоммерческие условия моделей",
        "recovery_requirement_nvidia": "условия NVIDIA VFX",
        "recovery_requirement_unresolved": (
            "предупреждение о неустановленных лицензиях"
        ),
        "recovery_requirements_none": "ничего",
        "recovery_details_failed": (
            "Не удалось прочитать настройки выбранной очереди: {error}"
        ),
        "recovery_select_label": "Очередь для восстановления",
        "recovery_choice": (
            "{batch_id} · обновлено {updated_at} · ожидает {pending}/{total}"
        ),
        "recovery_resume_button": "Возобновить выбранную очередь",
        "recovery_dismiss_button": "Скрыть",
        "recovery_none": "Очередей для восстановления больше нет.",
        "recovery_resume_ready": (
            "Возобновляется обработка {total} видео в {folder}. Готовые файлы "
            "проверены повторно; выполнятся только незавершённые этапы."
        ),
        "recovery_validation_progress": (
            "Проверка завершённых результатов: {completed}/{total}"
        ),
        "recovery_already_active": "Другое восстановление уже выполняется.",
        "recovery_more_failures": (
            "ещё {count}; подробности в batch_state.json"
        ),
        "recovery_resume_failed": "Не удалось возобновить очередь: {error}",
        "recovery_source_changed": (
            "{name}: исходный файл отсутствует или изменён; восстановите "
            "оригинал перед повторным запуском этого элемента"
        ),
        "recovery_dismissed": (
            "Запись восстановления скрыта. Существующие файлы не удалены."
        ),
    },
    "uk": {
        "watermark_removal_label": "Видаляти водяні знаки",
        "watermark_removal_info": (
            "Увімкнено за замовчуванням для видалення водяних знаків Sora. "
            "Вимкніть, щоб виконувати лише додаткове очищення NVIDIA, "
            "масштабування або обидва етапи. Вихідні файли не перезаписуються."
        ),
        "processing_action_required": (
            "Увімкніть видалення водяних знаків, очищення NVIDIA або "
            "масштабування NVIDIA."
        ),
        "runtime_upscale_only": (
            "**Прискорення:** {device} | Видалення водяних знаків: вимкнено | "
            "Обробка лише NVIDIA"
        ),
        "runtime_no_processing": (
            "**Прискорення:** {device} | Видалення водяних знаків: вимкнено | "
            "Обробка NVIDIA: вимкнена — виберіть принаймні одну дію"
        ),
        "postprocess_label": "Додаткова обробка",
        "postprocess_info": (
            "Додаткове очищення NVIDIA виконується у вихідній роздільності, "
            "а вибране масштабування йде після нього та зберігає пропорції. "
            "Коли видалення водяного знака ввімкнено, кожна нативна "
            "майстер-копія `*_clean` залишається доступною. Під час першого "
            "використання середовище NVIDIA VFX завантажується після прийняття "
            "окремих умов NVIDIA."
        ),
        "postprocess_none": "Немає — без обробки NVIDIA",
        "postprocess_nvidia": (
            "Очищення та/або масштабування відео NVIDIA (CUDA)"
        ),
        "nvidia_cleanup_label": "Очищення NVIDIA",
        "nvidia_cleanup_info": (
            "Необов’язкова обробка у вихідній роздільності перед "
            "масштабуванням. Шумозаглушення зменшує шум стиснення; усунення "
            "розмиття відновлює чіткість країв."
        ),
        "nvidia_strength_label": "Сила очищення",
        "nvidia_strength_info": (
            "Керує вибраним ефектом очищення у вихідній роздільності. "
            "Типово рекомендовано низьку силу."
        ),
        "nvidia_upscale_label": "Масштабувати з NVIDIA",
        "nvidia_upscale_info": (
            "За бажанням збільшує відео після очищення, зберігаючи "
            "співвідношення сторін. Проміжний файл очищення не зберігається."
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
            "«Стандартне — високе» рекомендовано для типового вихідного відео. "
            "«Стандартне — ультра» забезпечує максимальну якість стандартного "
            "режиму. Окремі режими «Чисте — високе» та «Чисте — ультра» "
            "призначені для вже чистих вихідних відео з високим бітрейтом."
        ),
        "nvidia_quality_standard_high": (
            "Стандартне — високе (рекомендовано)"
        ),
        "nvidia_quality_standard_ultra": (
            "Стандартне — ультра (максимальна стандартна якість)"
        ),
        "nvidia_quality_clean_high": "Чисте — високе (рекомендовано)",
        "nvidia_quality_clean_ultra": "Чисте — ультра (максимум деталей)",
        "nvidia_quality_compressed": "Стиснене — пригнічення артефактів",
        "nvidia_cleanup_off": "Вимк. — без очищення",
        "nvidia_cleanup_denoise": (
            "Шумозаглушення — зменшити шум стиснення"
        ),
        "nvidia_cleanup_deblur": (
            "Усунення розмиття — відновити чіткість країв"
        ),
        "nvidia_strength_low": "Низька",
        "nvidia_strength_medium": "Середня",
        "nvidia_strength_high": "Висока",
        "nvidia_strength_ultra": "Ультра",
        "nvidia_codec_auto": "Авто — H.264 до 4K; HEVC понад 4K",
        "nvidia_codec_h264": "H.264 — широка сумісність",
        "nvidia_codec_hevc": "HEVC — для вищої роздільності",
        "nvidia_codec_label": "Кодек виведення NVIDIA",
        "nvidia_codec_info": (
            "Авто використовує H.264, коли обидві сторони результату не "
            "перевищують 4096 пікселів, і HEVC, коли хоча б одна сторона "
            "перевищує 4096."
        ),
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
            "очищення чи масштабування NVIDIA."
        ),
        "runtime_postprocess": " | Додаткова обробка: {postprocess}",
        "postprocess_none_status": "немає",
        "postprocess_nvidia_ready": (
            "Обробка відео NVIDIA готова"
        ),
        "postprocess_nvidia_first_use": (
            "Для обробки відео NVIDIA потрібне перше завантаження середовища"
        ),
        "postprocess_nvidia_unavailable": (
            "Обробка відео NVIDIA недоступна "
            "(потрібні Windows x64, portable CPython 3.13.15 і NVIDIA CUDA)"
        ),
        "phase_release_cleaner": "Вивантаження моделей видалення водяного знака",
        "phase_prepare_upscaler": "Підготовка обробки відео NVIDIA",
        "phase_upscale": "Обробка за допомогою NVIDIA Video Effects",
        "upscale_phase_start": (
            "Обробка NVIDIA запускається для {total} придатних "
            "відео. Усі вхідні файли залишаться без змін."
        ),
        "upscale_only_phase_start": (
            "Видалення водяних знаків вимкнено. Обробка NVIDIA запускається "
            "для {total} придатних вихідних відео. Вихідні файли залишаться "
            "без змін."
        ),
        "item_upscale_complete": (
            "Обробку NVIDIA завершено {index}/{total}: {output}. "
            "Вхідний файл збережено."
        ),
        "item_upscale_failed": (
            "Помилка обробки NVIDIA {index}/{total}: {name}: {error}. "
            "Вхідний файл збережено."
        ),
        "upscale_setup_failed": (
            "Не вдалося запустити обробку відео NVIDIA: {error}. "
            "Усі вхідні файли залишаться без змін."
        ),
        "batch_upscale_summary": (
            "Обробка NVIDIA створила {completed} із {total} придатних версій."
        ),
        "batch_upscale_failures": (
            "Помилок обробки NVIDIA: {count}: {details}"
        ),
        "upscale_skipped_resolution": (
            "{name}: пропущено при {width}x{height}; обрана ціль не збільшить "
            "відео без зменшення; вхідний файл збережено"
        ),
        "nvidia_upscale_omitted_native": (
            "{name}: вибрана ціль не збільшить відео {width}x{height}; очищення "
            "продовжиться у вихідній роздільності без масштабування"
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
            "{name}: обробку NVIDIA завершено з попередженням про збереження "
            "потоків: {details}"
        ),
        "stop_button": "Зупинити поточну чергу",
        "stopping_button": "Зупинення…",
        "cancel_requested": (
            "Запит на зупинку прийнято. Поточна операція зупиниться в найближчій "
            "безпечній точці."
        ),
        "batch_cancelled": (
            "Чергу зупинено користувачем; готові результати та вхідні файли "
            "збережено."
        ),
        "recovery_heading": "### Відновити перервану чергу",
        "recovery_help": (
            "У попередній черзі залишилася незавершена робота. Відновлення "
            "запускається вручну: готові файли перевіряються повторно, а "
            "повторюються лише очікувані або перервані етапи."
        ),
        "recovery_setting_on": "Увімк.",
        "recovery_setting_off": "Вимк.",
        "recovery_settings_summary": (
            "**Відновлені налаштування (незмінні для цього запуску):** "
            "очікує {pending}/{total}; водяний знак={watermark}; "
            "обробник={cleaner}; вивід={output_quality}; маска={mask}; "
            "усунення шуму={denoise}; усунення розмиття={deblur}; "
            "масштабування={upscale}; модель масштабування="
            "{upscale_quality}; кодек={codec}."
        ),
        "recovery_requirements_summary": (
            "**Потрібно повторно прийняти для цього запуску:** {requirements}. "
            "Ці підтвердження стосуються лише відновлення та не змінюють "
            "відновлені налаштування обробки."
        ),
        "recovery_requirement_noncommercial": "некомерційні умови моделей",
        "recovery_requirement_nvidia": "умови NVIDIA VFX",
        "recovery_requirement_unresolved": (
            "попередження про невизначені ліцензії"
        ),
        "recovery_requirements_none": "нічого",
        "recovery_details_failed": (
            "Не вдалося прочитати налаштування вибраної черги: {error}"
        ),
        "recovery_select_label": "Черга для відновлення",
        "recovery_choice": (
            "{batch_id} · оновлено {updated_at} · очікує {pending}/{total}"
        ),
        "recovery_resume_button": "Відновити вибрану чергу",
        "recovery_dismiss_button": "Приховати",
        "recovery_none": "Черг для відновлення більше немає.",
        "recovery_resume_ready": (
            "Відновлюється обробка {total} відео в {folder}. Готові файли "
            "перевірено повторно; виконуватимуться лише незавершені етапи."
        ),
        "recovery_validation_progress": (
            "Перевірка завершених результатів: {completed}/{total}"
        ),
        "recovery_already_active": "Інше відновлення вже виконується.",
        "recovery_more_failures": (
            "ще {count}; подробиці в batch_state.json"
        ),
        "recovery_resume_failed": "Не вдалося відновити чергу: {error}",
        "recovery_source_changed": (
            "{name}: вихідний файл відсутній або змінений; відновіть оригінал "
            "перед повторним запуском цього елемента"
        ),
        "recovery_dismissed": (
            "Запис відновлення приховано. Наявні файли не видалено."
        ),
    },
    "de": {
        "watermark_removal_label": "Wasserzeichen entfernen",
        "watermark_removal_info": (
            "Standardmäßig für die Entfernung von Sora-Wasserzeichen "
            "aktiviert. Schalten Sie dies aus, um nur die optionale NVIDIA-"
            "Bereinigung, Hochskalierung oder beides auszuführen. Quelldateien "
            "werden nie überschrieben."
        ),
        "processing_action_required": (
            "Aktivieren Sie Wasserzeichenentfernung, NVIDIA-Bereinigung oder "
            "NVIDIA-Hochskalierung."
        ),
        "runtime_upscale_only": (
            "**Beschleunigung:** {device} | Wasserzeichenentfernung: aus | "
            "Reine NVIDIA-Verarbeitung"
        ),
        "runtime_no_processing": (
            "**Beschleunigung:** {device} | Wasserzeichenentfernung: aus | "
            "NVIDIA-Verarbeitung: aus — wählen Sie mindestens eine Aktion"
        ),
        "postprocess_label": "Optionale Nachbearbeitung",
        "postprocess_info": (
            "Die optionale NVIDIA-Bereinigung läuft in Quellauflösung; eine "
            "gewählte Hochskalierung folgt danach und erhält das "
            "Seitenverhältnis. Bei aktivierter Wasserzeichenentfernung bleibt "
            "jeder native `*_clean`-Master verfügbar. Beim ersten Einsatz wird "
            "die festgeschriebene NVIDIA-VFX-Laufzeit nach Zustimmung zu den "
            "separaten NVIDIA-Bedingungen geladen."
        ),
        "postprocess_none": "Keine — keine NVIDIA-Verarbeitung",
        "postprocess_nvidia": (
            "NVIDIA-Videobereinigung und/oder -Hochskalierung (CUDA)"
        ),
        "nvidia_cleanup_label": "NVIDIA-Bereinigung",
        "nvidia_cleanup_info": (
            "Optionale Verarbeitung in Quellauflösung vor der Hochskalierung. "
            "Entrauschen mindert Kompressionsrauschen; Unschärfe reduzieren "
            "stellt die Kantenschärfe wieder her."
        ),
        "nvidia_strength_label": "Bereinigungsstärke",
        "nvidia_strength_info": (
            "Steuert den gewählten Bereinigungseffekt in Quellauflösung. "
            "Niedrig ist die empfohlene Voreinstellung."
        ),
        "nvidia_upscale_label": "Mit NVIDIA hochskalieren",
        "nvidia_upscale_info": (
            "Vergrößert das Video optional nach der Bereinigung und erhält "
            "dabei das Seitenverhältnis. Es wird keine Bereinigungs-"
            "Zwischendatei gespeichert."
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
            "Standard Hoch wird für typische Quellvideos empfohlen. Standard "
            "Ultra bietet die höchste Qualität im Standardmodus. Die separaten "
            "Modi Saubere Quelle Hoch und Saubere Quelle Ultra sind für bereits "
            "saubere Quellen mit hoher Bitrate vorgesehen."
        ),
        "nvidia_quality_standard_high": "Standard Hoch — empfohlen",
        "nvidia_quality_standard_ultra": (
            "Standard Ultra — maximale Standardqualität"
        ),
        "nvidia_quality_clean_high": "Sauber Hoch — empfohlen",
        "nvidia_quality_clean_ultra": "Sauber Ultra — maximale Details",
        "nvidia_quality_compressed": "Komprimiert — Artefakte unterdrücken",
        "nvidia_cleanup_off": "Aus — keine Bereinigung",
        "nvidia_cleanup_denoise": (
            "Entrauschen — Kompressionsrauschen verringern"
        ),
        "nvidia_cleanup_deblur": (
            "Unschärfe reduzieren — Kantenschärfe wiederherstellen"
        ),
        "nvidia_strength_low": "Niedrig",
        "nvidia_strength_medium": "Mittel",
        "nvidia_strength_high": "Hoch",
        "nvidia_strength_ultra": "Ultra",
        "nvidia_codec_auto": "Automatisch — H.264 bis 4K; HEVC über 4K",
        "nvidia_codec_h264": "H.264 — breite Kompatibilität",
        "nvidia_codec_hevc": "HEVC — für höhere Auflösungen",
        "nvidia_codec_label": "NVIDIA-Ausgabecodec",
        "nvidia_codec_info": (
            "Automatisch verwendet H.264, wenn beide Ausgabedimensionen "
            "höchstens 4096 Pixel betragen, und HEVC, sobald eine Dimension "
            "4096 überschreitet."
        ),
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
            "Akzeptieren Sie die separaten NVIDIA-Bedingungen, bevor die "
            "NVIDIA-Bereinigung oder -Hochskalierung installiert oder "
            "verwendet wird."
        ),
        "runtime_postprocess": " | Nachbearbeitung: {postprocess}",
        "postprocess_none_status": "keine",
        "postprocess_nvidia_ready": (
            "NVIDIA-Videoverarbeitung ist bereit"
        ),
        "postprocess_nvidia_first_use": (
            "NVIDIA-Videoverarbeitung benötigt den erstmaligen Laufzeit-Download"
        ),
        "postprocess_nvidia_unavailable": (
            "NVIDIA-Videoverarbeitung nicht verfügbar "
            "(Windows x64, portables CPython 3.13.15 und NVIDIA CUDA erforderlich)"
        ),
        "phase_release_cleaner": "Modelle zur Wasserzeichenentfernung entladen",
        "phase_prepare_upscaler": "NVIDIA-Videoverarbeitung vorbereiten",
        "phase_upscale": "Mit NVIDIA Video Effects verarbeiten",
        "upscale_phase_start": (
            "NVIDIA-Verarbeitung startet für {total} geeignete "
            "Videos. Alle Eingabedateien bleiben unverändert."
        ),
        "upscale_only_phase_start": (
            "Die Wasserzeichenentfernung ist ausgeschaltet. NVIDIA-Verarbeitung "
            "startet für {total} geeignete Quellvideos. Die Quelldateien bleiben "
            "unverändert."
        ),
        "item_upscale_complete": (
            "NVIDIA-Verarbeitung abgeschlossen {index}/{total}: {output}. "
            "Die Eingabedatei bleibt erhalten."
        ),
        "item_upscale_failed": (
            "NVIDIA-Verarbeitung fehlgeschlagen {index}/{total}: {name}: "
            "{error}. "
            "Die Eingabedatei bleibt erhalten."
        ),
        "upscale_setup_failed": (
            "NVIDIA-Videoverarbeitung konnte nicht gestartet werden: {error}. "
            "Alle Eingabedateien bleiben unverändert."
        ),
        "batch_upscale_summary": (
            "NVIDIA-Verarbeitung erstellte {completed} von {total} "
            "geeigneten Ableitungen."
        ),
        "batch_upscale_failures": (
            "NVIDIA-Verarbeitung fehlgeschlagen {count}: {details}"
        ),
        "upscale_skipped_resolution": (
            "{name}: bei {width}x{height} übersprungen; das gewählte Ziel würde "
            "es nicht ohne Verkleinerung vergrößern; die Eingabedatei bleibt "
            "erhalten"
        ),
        "nvidia_upscale_omitted_native": (
            "{name}: Das gewählte Ziel würde das Video mit {width}x{height} "
            "nicht vergrößern; die Bereinigung wird in nativer Auflösung ohne "
            "Hochskalierung fortgesetzt"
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
            "{name}: NVIDIA-Verarbeitung mit Warnung zur Stream-Erhaltung "
            "abgeschlossen: {details}"
        ),
        "stop_button": "Aktuellen Stapel stoppen",
        "stopping_button": "Wird gestoppt…",
        "cancel_requested": (
            "Stopp angefordert. Der laufende Vorgang endet am nächsten "
            "sicheren Punkt."
        ),
        "batch_cancelled": (
            "Stapel vom Benutzer gestoppt; fertige Ausgaben und Eingabedateien "
            "wurden behalten."
        ),
        "recovery_heading": "### Unterbrochenen Stapel wiederherstellen",
        "recovery_help": (
            "Ein früherer Stapel enthält unfertige Arbeit. Die Fortsetzung "
            "erfolgt manuell: Fertige Dateien werden erneut geprüft und nur "
            "ausstehende oder unterbrochene Schritte wiederholt."
        ),
        "recovery_setting_on": "Ein",
        "recovery_setting_off": "Aus",
        "recovery_settings_summary": (
            "**Wiederhergestellte Einstellungen (für diese Fortsetzung "
            "fest):** {pending}/{total} offen; Wasserzeichen={watermark}; "
            "Bereiniger={cleaner}; Ausgabe={output_quality}; Maske={mask}; "
            "Entrauschen={denoise}; Schärfen={deblur}; "
            "Hochskalieren={upscale}; Upscale-Modell={upscale_quality}; "
            "Codec={codec}."
        ),
        "recovery_requirements_summary": (
            "**Für diese Fortsetzung erneut zu bestätigen:** {requirements}. "
            "Diese Bestätigungen gelten nur für diesen Lauf und ändern die "
            "wiederhergestellten Verarbeitungseinstellungen nicht."
        ),
        "recovery_requirement_noncommercial": (
            "nichtkommerzielle Modellbedingungen"
        ),
        "recovery_requirement_nvidia": "NVIDIA-VFX-Bedingungen",
        "recovery_requirement_unresolved": (
            "Warnung zu ungeklärten Lizenzen"
        ),
        "recovery_requirements_none": "keine",
        "recovery_details_failed": (
            "Die Einstellungen des ausgewählten Stapels konnten nicht "
            "gelesen werden: {error}"
        ),
        "recovery_select_label": "Wiederherstellbarer Stapel",
        "recovery_choice": (
            "{batch_id} · aktualisiert {updated_at} · {pending}/{total} offen"
        ),
        "recovery_resume_button": "Ausgewählten Stapel fortsetzen",
        "recovery_dismiss_button": "Verwerfen",
        "recovery_none": "Keine wiederherstellbaren Stapel mehr vorhanden.",
        "recovery_resume_ready": (
            "{total} Videos in {folder} werden fortgesetzt. Fertige Dateien "
            "wurden erneut geprüft; nur unfertige Schritte werden ausgeführt."
        ),
        "recovery_validation_progress": (
            "Fertige Ausgaben werden geprüft: {completed}/{total}"
        ),
        "recovery_already_active": (
            "Eine andere Wiederherstellung läuft bereits."
        ),
        "recovery_more_failures": (
            "+{count} weitere; siehe batch_state.json"
        ),
        "recovery_resume_failed": (
            "Der Stapel konnte nicht fortgesetzt werden: {error}"
        ),
        "recovery_source_changed": (
            "{name}: Quelldatei fehlt oder wurde geändert; stellen Sie die "
            "Originaldatei vor dem Fortsetzen dieses Elements wieder her"
        ),
        "recovery_dismissed": (
            "Wiederherstellung verworfen. Vorhandene Dateien wurden nicht "
            "gelöscht."
        ),
    },
    "cho": {
        "watermark_removal_label": "Watermark a̱ kashuffi",
        "watermark_removal_info": (
            "Sora watermark a̱ kashuffi ka default ma̱ on. NVIDIA cleanup, "
            "upscale, keyu ho̱ tuklo ʋlla toksʋli ka off a̱ chi̱. Source file "
            "yʋt ik overwrite kiyo."
        ),
        "processing_action_required": (
            "Watermark removal, NVIDIA cleanup, keyu ho̱ NVIDIA upscale a̱ "
            "on chi̱."
        ),
        "runtime_upscale_only": (
            "**Pʋlhki:** {device} | Watermark removal: off | NVIDIA-only mode"
        ),
        "runtime_no_processing": (
            "**Pʋlhki:** {device} | Watermark removal: off | NVIDIA "
            "processing: off — action achʋffa a̱ atokoli"
        ),
        "postprocess_label": "Optional post-process",
        "postprocess_info": (
            "NVIDIA cleanup yʋt source resolution ma̱ ia; upscale atokolit "
            "yʋt cleanup ʋno ia micha aspect ratio a̱ kanchi. Watermark "
            "removal on ka, native `*_clean` master moma a̱ kanchi. First "
            "use ma̱ NVIDIA terms a̱ accept tukosh pinned NVIDIA VFX runtime "
            "download."
        ),
        "postprocess_none": "Kiyo — NVIDIA processing kiyo",
        "postprocess_nvidia": (
            "NVIDIA video cleanup keyu ho̱ upscale (CUDA)"
        ),
        "nvidia_cleanup_label": "NVIDIA cleanup",
        "nvidia_cleanup_info": (
            "Upscale ʋmmona source resolution ma̱ optional toksʋli. Denoise "
            "yʋt compression noise a̱ kobafa; Deblur yʋt edge a̱ clear ilapolli."
        ),
        "nvidia_strength_label": "Cleanup strength",
        "nvidia_strength_info": (
            "Source-resolution cleanup effect atokolit a̱ control. Iskitini "
            "yʋt default isht achukma."
        ),
        "nvidia_upscale_label": "NVIDIA isht upscale",
        "nvidia_upscale_info": (
            "Cleanup ʋno video a̱ optional upscale micha aspect ratio a̱ "
            "kanchi. Cleanup intermediate file ik ilatoba kiyo."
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
            "Standard High yʋt source video moma isht achukma. Standard Ultra "
            "yʋt standard mode quality chito. Clean-source High micha "
            "Clean-source Ultra yʋt source clean micha bitrate chito ʋlla "
            "isht pisa."
        ),
        "nvidia_quality_standard_high": "Standard High — isht achukma",
        "nvidia_quality_standard_ultra": (
            "Standard Ultra — standard quality chito"
        ),
        "nvidia_quality_clean_high": "Clean High — recommended",
        "nvidia_quality_clean_ultra": "Clean Ultra — detail lawa",
        "nvidia_quality_compressed": "Compressed — artifact a̱ kobafa",
        "nvidia_cleanup_off": "Kiyo — cleanup kiyo",
        "nvidia_cleanup_denoise": (
            "Denoise — compression noise a̱ kobafa"
        ),
        "nvidia_cleanup_deblur": (
            "Deblur — video a̱ clear ilapolli"
        ),
        "nvidia_strength_low": "Iskitini",
        "nvidia_strength_medium": "Aiitola",
        "nvidia_strength_high": "Chito",
        "nvidia_strength_ultra": "Chito lawa",
        "nvidia_codec_auto": "Auto — 4K ʋlla H.264; 4K taha HEVC",
        "nvidia_codec_h264": "H.264 — device lawa isht achukma",
        "nvidia_codec_hevc": "HEVC — resolution chito isht achukma",
        "nvidia_codec_label": "NVIDIA output codec",
        "nvidia_codec_info": (
            "Auto yʋt output side tuklo 4096 pixel ʋlla ma̱ H.264, side "
            "achʋffa 4096 taha ma̱ HEVC isht pisa."
        ),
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
            "NVIDIA cleanup keyu ho̱ upscale install/use ʋmmona, NVIDIA terms "
            "a̱ accept."
        ),
        "runtime_postprocess": " | Post-process: {postprocess}",
        "postprocess_none_status": "kiyo",
        "postprocess_nvidia_ready": (
            "NVIDIA video processing achukma"
        ),
        "postprocess_nvidia_first_use": (
            "NVIDIA video processing first-use runtime download a̱ poiyohmi"
        ),
        "postprocess_nvidia_unavailable": (
            "NVIDIA video processing ik achukmo "
            "(Windows x64, portable CPython 3.13.15, NVIDIA CUDA a̱ poiyohmi)"
        ),
        "phase_release_cleaner": "Watermark-removal model moma release",
        "phase_prepare_upscaler": "NVIDIA video processing isht hoponi",
        "phase_upscale": "NVIDIA Video Effects isht toksʋli",
        "upscale_phase_start": (
            "NVIDIA processing yʋt eligible video {total} isht ia. "
            "Input file moma yʋt ik hilachi kiyo."
        ),
        "upscale_only_phase_start": (
            "Watermark removal yʋt off. NVIDIA processing yʋt eligible source "
            "video {total} isht ia. Original file yʋt ik hilachi kiyo."
        ),
        "item_upscale_complete": (
            "NVIDIA processing {index}/{total} isht taloa: {output}. "
            "Input file a̱ kanchi."
        ),
        "item_upscale_failed": (
            "NVIDIA processing {index}/{total} ik asha: {name}: {error}. "
            "Input file a̱ kanchi."
        ),
        "upscale_setup_failed": (
            "NVIDIA video processing ik ia: {error}. "
            "Input file moma yʋt ik hilachi kiyo."
        ),
        "batch_upscale_summary": (
            "NVIDIA processing yʋt eligible derivative {completed}/{total} ikbi."
        ),
        "batch_upscale_failures": (
            "NVIDIA processing ik asha {count}: {details}"
        ),
        "upscale_skipped_resolution": (
            "{name}: {width}x{height} ʋba, yʋt skip; selected target yʋt "
            "downscale keyu ka ik upscali hinla; input file a̱ kanchi"
        ),
        "nvidia_upscale_omitted_native": (
            "{name}: selected target yʋt {width}x{height} video a̱ ik "
            "upscali hinla; native-resolution cleanup yʋt upscale kiyo hosh "
            "maha̱ya"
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
            "{name}: NVIDIA processing isht taloa, stream kanchi warning: "
            "{details}"
        ),
        "stop_button": "Batch yʋt isht kobafa",
        "stopping_button": "Kobafa tok…",
        "cancel_requested": (
            "Kobafa a̱ bínni. Current work yʋt safe point ma̱ kobafa."
        ),
        "batch_cancelled": (
            "User yʋt batch kobafa; completed output micha input file yʋt "
            "kanchi."
        ),
        "recovery_heading": "### Batch kobafa tuk a̱ ilapolli",
        "recovery_help": (
            "Batch himona yʋt work ik im aiokpanchi kiyo. Resume yʋt manual; "
            "file taloa a̱ falamʋt pisa, pending/interrupted stage ʋlla toksʋli."
        ),
        "recovery_setting_on": "A̱ yesi",
        "recovery_setting_off": "Iksho",
        "recovery_settings_summary": (
            "**Settings a̱ ilapolli (resume ilʋppa ʋt hilachi hinla kiyo):** "
            "{pending}/{total} pending; watermark={watermark}; "
            "cleaner={cleaner}; output={output_quality}; mask={mask}; "
            "denoise={denoise}; deblur={deblur}; upscale={upscale}; "
            "upscale model={upscale_quality}; codec={codec}."
        ),
        "recovery_requirements_summary": (
            "**Resume ilʋppa ʋt falamʋt accept achi:** {requirements}. "
            "Acceptance ilʋppa yʋt resume run ilʋppa ʋlla isht ishi, "
            "restored processing settings a̱ hilachi kiyo."
        ),
        "recovery_requirement_noncommercial": "model non-commercial terms",
        "recovery_requirement_nvidia": "NVIDIA VFX terms",
        "recovery_requirement_unresolved": "unresolved-license warning",
        "recovery_requirements_none": "Iksho",
        "recovery_details_failed": (
            "Batch atokoli settings a̱ pisa hinla kiyo: {error}"
        ),
        "recovery_select_label": "Batch a̱ ilapolli",
        "recovery_choice": (
            "{batch_id} · {updated_at} update · {pending}/{total} pending"
        ),
        "recovery_resume_button": "Batch atokoli a̱ resume",
        "recovery_dismiss_button": "Kashoffi",
        "recovery_none": "Batch a̱ ilapolli iksho.",
        "recovery_resume_ready": (
            "Video {total} yʋt {folder} anu̱ka resume. File taloa a̱ falamʋt "
            "pisa; work ik im aiokpanchi kiyo ʋlla toksʋli."
        ),
        "recovery_validation_progress": (
            "Completed output pisa: {completed}/{total}"
        ),
        "recovery_already_active": "Recovery atukla yʋt pila bano.",
        "recovery_more_failures": "+{count} more; batch_state.json pisa",
        "recovery_resume_failed": "Batch a̱ resume hinla kiyo: {error}",
        "recovery_source_changed": (
            "{name}: source file iksho keyu ho̱ hilachi; item ilʋppa resume "
            "bʋnna ka original file a̱ ilapolli"
        ),
        "recovery_dismissed": (
            "Recovery record a̱ kashoffi. File hosh delete iksho."
        ),
    },
}

for _language, _strings in _POSTPROCESS_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_strings)

_RC9_NVIDIA_TRANSLATIONS = {
    "ru": {
        "nvidia_denoise_enabled_label": "Шумоподавление NVIDIA",
        "nvidia_denoise_enabled_info": (
            "Необязательное удаление шума и артефактов сжатия без изменения "
            "разрешения. Если включены другие этапы, выполняется перед "
            "устранением размытия и масштабированием."
        ),
        "nvidia_denoise_strength_label": "Сила шумоподавления",
        "nvidia_denoise_strength_info": (
            "По умолчанию рекомендуется низкая. Более сильная обработка "
            "может смягчить намеренное зерно и мелкие текстуры."
        ),
        "nvidia_deblur_enabled_label": "Устранение размытия NVIDIA",
        "nvidia_deblur_enabled_info": (
            "Необязательное восстановление чёткости без изменения "
            "разрешения. Выполняется после шумоподавления и перед "
            "масштабированием."
        ),
        "nvidia_deblur_strength_label": "Сила устранения размытия",
        "nvidia_deblur_strength_info": (
            "По умолчанию рекомендуется низкая. Более сильная обработка "
            "может создать ореолы или звон на сжатом видео."
        ),
        "nvidia_cleanup_chain_warning": (
            "Предупреждение — расширенная цепочка: сначала выполняется "
            "шумоподавление, затем устранение размытия и необязательное "
            "масштабирование. Оба эффекта могут чрезмерно обработать мелкие "
            "текстуры; начните с низкой силы для каждого."
        ),
    },
    "uk": {
        "nvidia_denoise_enabled_label": "Шумозаглушення NVIDIA",
        "nvidia_denoise_enabled_info": (
            "Необов’язкове зменшення шуму й артефактів стиснення без зміни "
            "роздільності. Якщо ввімкнено інші етапи, виконується перед "
            "усуненням розмиття та масштабуванням."
        ),
        "nvidia_denoise_strength_label": "Сила шумозаглушення",
        "nvidia_denoise_strength_info": (
            "Типово рекомендовано низьку. Сильніша обробка може пом’якшити "
            "навмисне зерно та дрібні текстури."
        ),
        "nvidia_deblur_enabled_label": "Усунення розмиття NVIDIA",
        "nvidia_deblur_enabled_info": (
            "Необов’язкове відновлення чіткості без зміни роздільності. "
            "Виконується після шумозаглушення та перед масштабуванням."
        ),
        "nvidia_deblur_strength_label": "Сила усунення розмиття",
        "nvidia_deblur_strength_info": (
            "Типово рекомендовано низьку. Сильніша обробка може створити "
            "ореоли або дзвін на стисненому відео."
        ),
        "nvidia_cleanup_chain_warning": (
            "Попередження — розширений ланцюжок: спочатку шумозаглушення, "
            "потім усунення розмиття й необов’язкове масштабування. Обидва "
            "ефекти можуть надмірно обробити дрібні текстури; почніть із "
            "низької сили для кожного."
        ),
    },
    "de": {
        "nvidia_denoise_enabled_label": "Mit NVIDIA entrauschen",
        "nvidia_denoise_enabled_info": (
            "Optionale Rausch- und Kompressionsartefaktminderung bei "
            "unveränderter Auflösung. Sie läuft vor Schärfung und "
            "Hochskalierung, wenn diese aktiviert sind."
        ),
        "nvidia_denoise_strength_label": "Entrauschungsstärke",
        "nvidia_denoise_strength_info": (
            "Niedrig ist die empfohlene Voreinstellung. Höhere Stärken "
            "können beabsichtigtes Korn und feine Texturen glätten."
        ),
        "nvidia_deblur_enabled_label": "Mit NVIDIA schärfen",
        "nvidia_deblur_enabled_info": (
            "Optionale Wiederherstellung der Kantenschärfe bei unveränderter "
            "Auflösung. Sie läuft nach Entrauschen und vor Hochskalierung."
        ),
        "nvidia_deblur_strength_label": "Schärfungsstärke",
        "nvidia_deblur_strength_info": (
            "Niedrig ist die empfohlene Voreinstellung. Höhere Stärken "
            "können bei komprimiertem Material Halos oder Ringing erzeugen."
        ),
        "nvidia_cleanup_chain_warning": (
            "Warnung — erweiterte Kette: zuerst Entrauschen, dann Schärfen "
            "und optional Hochskalieren. Beide Effekte zusammen können feine "
            "Texturen überbearbeiten; beginnen Sie jeweils mit Niedrig."
        ),
    },
    "cho": {
        "nvidia_denoise_enabled_label": "NVIDIA isht noise a̱ kobafa",
        "nvidia_denoise_enabled_info": (
            "Source resolution ik a̱lhtoba kiyo, noise micha compression "
            "artifact a̱ kobafa. Deblur micha upscale a̱ enabled ho̱, yamma "
            "moma bínili."
        ),
        "nvidia_denoise_strength_label": "Denoise strength",
        "nvidia_denoise_strength_info": (
            "Low yʋt recommended. Strength chito yʋt grain micha texture "
            "iskitini a̱ soft ishi."
        ),
        "nvidia_deblur_enabled_label": "NVIDIA isht blur a̱ kobafa",
        "nvidia_deblur_enabled_info": (
            "Source resolution ik a̱lhtoba kiyo, edge clarity a̱ ilapolli. "
            "Denoise ilappat, upscale bínili."
        ),
        "nvidia_deblur_strength_label": "Deblur strength",
        "nvidia_deblur_strength_info": (
            "Low yʋt recommended. Strength chito yʋt compressed video a̱ "
            "halo micha ringing ishi hinla."
        ),
        "nvidia_cleanup_chain_warning": (
            "Holisso — advanced cleanup chain: Denoise yʋt bínili, Deblur "
            "yʋt ilappat, micha optional upscale yʋt falama. Cleanup ishko "
            "moma yʋt texture iskitini a̱ overprocess ishi hinla; Low atokoli."
        ),
    },
}

for _language, _strings in _RC9_NVIDIA_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_strings)

_RC9_COMPLIANCE_TRANSLATIONS = {
    "ru": {
        "technical_license_warning": (
            "### Техническое предупреждение о лицензиях\n"
            "Этот аудит компонентов является технической документацией, а "
            "не юридической консультацией. Статус некоторых детекторов и "
            "моделей остаётся неурегулированным. Подтверждение означает "
            "только ознакомление; оно не предоставляет разрешение, не "
            "устраняет лицензионные вопросы и не разрешает использование."
        ),
        "unresolved_license_accept_label": (
            "Я понимаю, что лицензии некоторых детекторов и моделей остаются "
            "неурегулированными"
        ),
        "unresolved_license_accept_info": (
            "Это относится к текущим весам детектора и, где применимо, к "
            "описанным вопросам происхождения LaMa, PCM и SPyNet. Ознакомьтесь "
            "с THIRD_PARTY_COMPONENTS.json и THIRD_PARTY_NOTICES.md. Этот "
            "флажок не является разрешением или юридическим заключением."
        ),
        "pipeline_complete": "Обработка завершена. Результаты: {outputs}",
        "pipeline_partial": (
            "Обработка завершена частично. Результаты: {outputs}; ошибок: "
            "{failed}. {details}"
        ),
        "pipeline_cancelled": (
            "Обработка остановлена. Готовые результаты сохранены: {outputs}"
        ),
        "pipeline_setup_failed": "Не удалось запустить обработку: {error}",
    },
    "uk": {
        "technical_license_warning": (
            "### Технічне попередження щодо ліцензій\n"
            "Цей аудит компонентів є технічною документацією, а не юридичною "
            "консультацією. Статус деяких детекторів і моделей залишається "
            "неврегульованим. Підтвердження означає лише ознайомлення; воно "
            "не надає дозволу, не розв’язує ліцензійних питань і не дозволяє "
            "використання."
        ),
        "unresolved_license_accept_label": (
            "Я розумію, що ліцензії деяких детекторів і моделей залишаються "
            "неврегульованими"
        ),
        "unresolved_license_accept_info": (
            "Це стосується поточних ваг детектора та, де застосовно, "
            "задокументованих питань походження LaMa, PCM і SPyNet. "
            "Перегляньте THIRD_PARTY_COMPONENTS.json і "
            "THIRD_PARTY_NOTICES.md. Цей прапорець не є дозволом або "
            "юридичним висновком."
        ),
        "pipeline_complete": "Обробку завершено. Результати: {outputs}",
        "pipeline_partial": (
            "Обробку завершено частково. Результати: {outputs}; помилок: "
            "{failed}. {details}"
        ),
        "pipeline_cancelled": (
            "Обробку зупинено. Готові результати збережено: {outputs}"
        ),
        "pipeline_setup_failed": "Не вдалося запустити обробку: {error}",
    },
    "de": {
        "technical_license_warning": (
            "### Technischer Lizenzhinweis\n"
            "Diese Komponentenprüfung ist technische Dokumentation und keine "
            "Rechtsberatung. Bei einigen Detektoren und Modellen sind "
            "Lizenzfragen weiterhin ungeklärt. Die Bestätigung dokumentiert "
            "nur die Kenntnisnahme; sie erteilt keine Erlaubnis, klärt keine "
            "Lizenz und berechtigt nicht zur Nutzung."
        ),
        "unresolved_license_accept_label": (
            "Mir ist bewusst, dass Lizenzen einiger Detektoren und Modelle "
            "weiterhin ungeklärt sind"
        ),
        "unresolved_license_accept_info": (
            "Dies betrifft die aktuellen Detektorgewichte sowie gegebenenfalls "
            "die dokumentierten Herkunftsfragen zu LaMa, PCM und SPyNet. Lesen "
            "Sie THIRD_PARTY_COMPONENTS.json und THIRD_PARTY_NOTICES.md. Das "
            "Aktivieren ist weder eine Erlaubnis noch eine rechtliche Freigabe."
        ),
        "pipeline_complete": "Verarbeitung abgeschlossen. Ausgaben: {outputs}",
        "pipeline_partial": (
            "Verarbeitung teilweise abgeschlossen. Ausgaben: {outputs}; "
            "fehlgeschlagen: {failed}. {details}"
        ),
        "pipeline_cancelled": (
            "Verarbeitung gestoppt. Fertige Ausgaben wurden beibehalten: "
            "{outputs}"
        ),
        "pipeline_setup_failed": (
            "Die Verarbeitung konnte nicht gestartet werden: {error}"
        ),
    },
    "cho": {
        "technical_license_warning": (
            "### Technical license holisso\n"
            "Component audit ilappat technical documentation, law anumpa ik "
            "im aiokpanchi kiyo. Detector micha model license holisso moma "
            "yʋt unresolved. Holisso ilʋppat a̱ accept chi ho̱, ithana achi "
            "ʋlla; permission ik im ishi kiyo, license ik im aiokpanchi kiyo, "
            "micha use a̱ authorize ik im ishi kiyo."
        ),
        "unresolved_license_accept_label": (
            "Detector micha model license holisso moma yʋt unresolved a̱ "
            "ithana"
        ),
        "unresolved_license_accept_info": (
            "Current detector weights micha LaMa, PCM, SPyNet provenance "
            "holisso yʋt applicable ho̱ ilapolli. THIRD_PARTY_COMPONENTS.json "
            "micha THIRD_PARTY_NOTICES.md a̱ pisa. Checkbox ilʋppat yʋt "
            "permission keyu ho̱ legal clearance kiyo."
        ),
        "pipeline_complete": "Processing isht taloa. Output: {outputs}",
        "pipeline_partial": (
            "Processing yʋt part isht taloa. Output: {outputs}; {failed} ik "
            "asha. {details}"
        ),
        "pipeline_cancelled": (
            "Processing a̱ kobafa. Output taloa yʋt kanchi: {outputs}"
        ),
        "pipeline_setup_failed": "Processing a̱ hoponi hinla kiyo: {error}",
    },
}

for _language, _strings in _RC9_COMPLIANCE_TRANSLATIONS.items():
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
