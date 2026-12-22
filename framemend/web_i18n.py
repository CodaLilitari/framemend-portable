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
    ("中文（简体）", "zh-Hans"),
    ("中文（繁體）", "zh-Hant"),
    ("日本語", "ja-JP"),
    ("한국어", "ko-KR"),
    ("Español (Latinoamérica)", "es-419"),
    ("Português (Brasil)", "pt-BR"),
    ("Français", "fr-FR"),
    ("ไทย", "th-TH"),
    ("Tiếng Việt", "vi-VN"),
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
        "6. Results appear immediately with compact stage suffixes "
        "`*_clean`, `*_dn`, `*_db`, and `*_up`; the longest complete chain is "
        "`*_clean_dn_db_up`. Results remain in the listed output folder\n\n"
        "**No ZIP step:** results stay as individual video files."
    ),
    "footer": (
        "---\n"
        "Original SoraWatermarkCleaner project by "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "FrameMend Portable maintained and released by **Andrei Pemberton** "
        "([@andreipemberton](https://github.com/andreipemberton)) · "
        "AI coding collaborator: **Coda Lilitari** "
        "(GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · "
        "[FrameMend Portable repository]"
        "(https://github.com/CodaLilitari/framemend-portable)\n\n"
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
        "6. Результаты сразу появляются с короткими суффиксами этапов "
        "`*_clean`, `*_dn`, `*_db` и `*_up`; самая длинная полная цепочка — "
        "`*_clean_dn_db_up`. Результаты остаются в указанной папке\n\n"
        "**Без ZIP:** результаты сохраняются отдельными видеофайлами."
    ),
    "footer": (
        "---\n"
        "Исходный проект SoraWatermarkCleaner: "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "FrameMend Portable поддерживает и выпускает **Andrei Pemberton** "
        "([@andreipemberton](https://github.com/andreipemberton)) · "
        "ИИ-соавтор: **Coda Lilitari** "
        "(GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · "
        "[Репозиторий FrameMend Portable]"
        "(https://github.com/CodaLilitari/framemend-portable)\n\n"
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
        "6. Результати одразу з’являються з короткими суфіксами етапів "
        "`*_clean`, `*_dn`, `*_db` і `*_up`; найдовший повний ланцюжок — "
        "`*_clean_dn_db_up`. Результати залишаються у вказаній папці\n\n"
        "**Без ZIP:** результати зберігаються окремими відеофайлами."
    ),
    "footer": (
        "---\n"
        "Початковий проєкт SoraWatermarkCleaner: "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "FrameMend Portable підтримує та випускає **Andrei Pemberton** "
        "([@andreipemberton](https://github.com/andreipemberton)) · "
        "ШІ-співавтор: **Coda Lilitari** "
        "(GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · "
        "[Репозиторій FrameMend Portable]"
        "(https://github.com/CodaLilitari/framemend-portable)\n\n"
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
        "6. Ergebnisse erscheinen sofort mit den kurzen Stufen-Endungen "
        "`*_clean`, `*_dn`, `*_db` und `*_up`; die längste vollständige Kette "
        "ist `*_clean_dn_db_up`. Sie bleiben im angegebenen Ausgabeordner\n\n"
        "**Kein ZIP-Schritt:** Ergebnisse bleiben einzelne Videodateien."
    ),
    "footer": (
        "---\n"
        "Originalprojekt SoraWatermarkCleaner von "
        "[linkedlist771](https://github.com/linkedlist771) · "
        "FrameMend Portable wird von **Andrei Pemberton** betreut und "
        "veröffentlicht "
        "([@andreipemberton](https://github.com/andreipemberton)) · "
        "KI-Entwicklungspartnerin: **Coda Lilitari** "
        "(GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · "
        "[FrameMend-Portable-Repository]"
        "(https://github.com/CodaLilitari/framemend-portable)\n\n"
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
        "6. Output yʋt short stage suffix `*_clean`, `*_dn`, `*_db`, micha "
        "`*_up` a̱ pisa; full chain yʋt `*_clean_dn_db_up`. Mihmak output "
        "folder anu̱ka ilatoba\n\n"
        "**ZIP kiyo:** output yʋt individual video file hosh ilatoba."
    ),
    "footer": (
        "---\n"
        "Original SoraWatermarkCleaner project yʋt "
        "[linkedlist771](https://github.com/linkedlist771) immi · "
        "FrameMend Portable yʋt **Andrei Pemberton** immi micha publish tuk "
        "([@andreipemberton](https://github.com/andreipemberton)) · "
        "AI coding collaborator: **Coda Lilitari** "
        "(GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · "
        "[FrameMend Portable repository]"
        "(https://github.com/CodaLilitari/framemend-portable)\n\n"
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
            "removal and **Keep watermark-removed master** are enabled, the "
            "native `*_clean` master remains available. First use downloads "
            "the pinned NVIDIA VFX runtime "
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
        "preserve_clean_master_label": "Keep watermark-removed master",
        "preserve_clean_master_info": (
            "Enabled by default. Keep the native `*_clean` result as well as "
            "the NVIDIA derivative. If disabled, the generated clean intermediate "
            "is deleted only after the derivative validates and a fresh strong "
            "validation confirms that the generated `*_clean` file is unchanged. "
            "A file replaced or edited by the user is never deleted. A failure, "
            "cancellation, or fatal NVIDIA setup error retains and surfaces the "
            "validated clean fallback for recovery."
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
            "{upscale_quality}; codec={codec}; clean master={clean_master}."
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
            "При включённых удалении водяного знака и **Сохранять мастер-копию без водяного знака** "
            "нативная мастер-копия `*_clean` остаётся доступной. При первом использовании среда "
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
        "preserve_clean_master_label": (
            "Сохранять мастер-копию без водяного знака"
        ),
        "preserve_clean_master_info": (
            "Включено по умолчанию. Сохраняет нативный результат `*_clean` "
            "вместе с производным NVIDIA. Если опция выключена, созданный "
            "промежуточный файл удаляется только после проверки производного и "
            "новой строгой проверки, подтверждающей, что созданный файл `*_clean` "
            "не изменён. Заменённый или отредактированный пользователем файл не "
            "удаляется. При ошибке, отмене или критической ошибке настройки NVIDIA "
            "проверенный чистый резервный файл сохраняется, показывается и остаётся "
            "доступным для восстановления."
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
            "{upscale_quality}; кодек={codec}; мастер без водяного знака="
            "{clean_master}."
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
            "Коли ввімкнено видалення водяного знака та **Зберігати майстер-копію без водяного знака**, "
            "нативна майстер-копія `*_clean` залишається доступною. Під час першого "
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
        "preserve_clean_master_label": (
            "Зберігати майстер-копію без водяного знака"
        ),
        "preserve_clean_master_info": (
            "Увімкнено типово. Зберігає нативний результат `*_clean` разом із "
            "похідним NVIDIA. Якщо вимкнено, створений проміжний файл видаляється "
            "лише після перевірки похідного та нової суворої перевірки, яка "
            "підтверджує, що створений файл `*_clean` не змінено. Замінений або "
            "відредагований користувачем файл ніколи не видаляється. У разі "
            "помилки, скасування чи критичної помилки налаштування NVIDIA "
            "перевірений чистий резервний файл зберігається, показується та "
            "лишається доступним для відновлення."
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
            "{upscale_quality}; кодек={codec}; майстер без водяного знака="
            "{clean_master}."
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
            "Seitenverhältnis. Wenn Wasserzeichenentfernung und **Master ohne "
            "Wasserzeichen behalten** aktiviert sind, bleibt der native "
            "`*_clean`-Master verfügbar. Beim ersten Einsatz wird "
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
        "preserve_clean_master_label": (
            "Master ohne Wasserzeichen behalten"
        ),
        "preserve_clean_master_info": (
            "Standardmäßig aktiviert. Behält das native `*_clean`-Ergebnis "
            "zusätzlich zum NVIDIA-Ergebnis. Wenn deaktiviert, wird die erzeugte "
            "Zwischendatei erst gelöscht, nachdem das Ergebnis validiert wurde und "
            "eine neue strenge Validierung bestätigt hat, dass die erzeugte "
            "`*_clean`-Datei unverändert ist. Eine vom Benutzer ersetzte oder "
            "bearbeitete Datei wird niemals gelöscht. Bei Fehler, Abbruch oder "
            "schwerwiegendem NVIDIA-Einrichtungsfehler bleibt die validierte "
            "saubere Ausweichdatei sichtbar und wiederherstellbar erhalten."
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
            "Codec={codec}; Clean-Master={clean_master}."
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
            "removal micha **Watermark-kashoffi master a̱ kanchi** on ka, "
            "native `*_clean` master a̱ kanchi. First "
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
        "preserve_clean_master_label": "Watermark-kashoffi master a̱ kanchi",
        "preserve_clean_master_info": (
            "Default ma̱ on. Native `*_clean` result micha NVIDIA derivative "
            "a̱ kanchi. Off ka, NVIDIA derivative validate tukosh micha fresh "
            "strong validation generated `*_clean` file ik ilaiyachi kiyo a̱ "
            "isht anumpuli tukosh generated clean intermediate ʋlla a̱ kashoffi. "
            "User file a̱ himona kvt edited kvt ik kashoffo kiyo. Failure, cancel, "
            "kvt fatal NVIDIA setup error ka validated clean fallback a̱ kanchi, "
            "ittola, micha recovery imisht a̱ ishi."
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
            "upscale model={upscale_quality}; codec={codec}; clean master="
            "{clean_master}."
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


# Simplified and Traditional Chinese are complete, first-class locales.  Keep
# these tables independent from English so a missing translation cannot
# silently turn part of the interface back into English.  Technical names,
# paths, URLs, and format placeholders remain byte-for-byte stable.
_SIMPLIFIED_CHINESE = {
    "language_label": "语言",
    "header": (
        "# 🎬 FrameMend Portable\n"
        "### Windows 版 Sora 水印移除工具——可移除水印、降噪、去模糊、"
        "放大视频，或为单个视频及整批视频组合这些步骤\n\n"
        "水印移除默认开启并保存 `<原文件名>_clean`。独立的 NVIDIA 控件可在"
        "原分辨率下清理、放大，或同时执行两者，无论是否移除水印。每个完成的"
        "结果都会立即显示在所列输出文件夹中。"
    ),
    "runtime": (
        "**加速：** {device} | YOLO {detector_precision} 批量 "
        "{detector_batch} | 已选后端：{backend} | {encoder}"
    ),
    "backend_lama_ready": "LaMa FP32 批量 {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQ 不可用（需要 CUDA）",
    "backend_propainter_ready": "ProPainter 可用（CUDA；模型按需下载）",
    "backend_propainter_unavailable": "ProPainter 不可用（需要 CUDA）",
    "backend_diffueraser_ready": (
        "DiffuEraser 可用（实验性；按需下载；速度极慢）"
    ),
    "backend_diffueraser_unavailable": "DiffuEraser 不可用（需要 CUDA）",
    "cuda_required_error": (
        "{backend} 需要支持 CUDA 的 NVIDIA GPU。若要使用较慢的 CPU 后备方案，"
        "请选择 LaMa。"
    ),
    "cleaning_mode_label": "清理模式",
    "cleaning_mode_info": (
        "LaMa 最快，并提供较慢的 CPU 后备方案。E2FGVI-HQ 需要 NVIDIA CUDA "
        "GPU，并利用相邻帧减少闪烁。ProPainter 是高质量时序方案。DiffuEraser "
        "仍属实验性且速度极慢。大型模型均按需下载。E2FGVI-HQ、ProPainter 及 "
        "DiffuEraser 的 ProPainter 先验仅限非商业用途。"
    ),
    "mode_lama": "快速 — LaMa",
    "mode_e2fgvi": "时序质量 — E2FGVI-HQ（需要 CUDA，较慢）",
    "mode_propainter": "高质量 — ProPainter（CUDA；按需模型）",
    "mode_diffueraser": "实验性 — DiffuEraser（CUDA；按需；速度极慢）",
    "nvidia_denoise_enabled_label": "使用 NVIDIA 降噪",
    "nvidia_denoise_enabled_info": (
        "可选的同分辨率噪声与压缩伪影抑制。若启用去模糊和放大，此步骤会先执行。"
    ),
    "nvidia_denoise_strength_label": "降噪强度",
    "nvidia_denoise_strength_info": (
        "建议默认使用低强度。更高强度可能会柔化有意保留的颗粒与细微纹理。"
    ),
    "nvidia_deblur_enabled_label": "使用 NVIDIA 去模糊",
    "nvidia_deblur_enabled_info": (
        "可选的同分辨率边缘清晰度恢复。启用时会在降噪之后、放大之前执行。"
    ),
    "nvidia_deblur_strength_label": "去模糊强度",
    "nvidia_deblur_strength_info": (
        "建议默认使用低强度。更高强度可能在压缩素材上产生光晕或振铃。"
    ),
    "nvidia_cleanup_chain_warning": (
        "警告——高级清理链：先降噪，再去模糊，最后按需放大。同时使用两种"
        "清理效果可能过度处理细微纹理；请先将两者都设为低。"
    ),
    "technical_license_warning": (
        "### 技术许可证警告\n"
        "本组件审计是技术文档，不是法律意见。部分检测器与模型条目仍未解决。"
        "确认此警告仅记录你已知悉；它不会授予许可、解决许可证问题或授权任何用途。"
    ),
    "unresolved_license_accept_label": (
        "我了解部分检测器与模型的许可证问题仍未解决"
    ),
    "unresolved_license_accept_info": (
        "这包括当前检测器权重，以及在适用情况下记录的 LaMa、PCM 与 SPyNet "
        "来源问题。请查阅 THIRD_PARTY_COMPONENTS.json 和 THIRD_PARTY_NOTICES.md。"
        "勾选此框并不代表获得许可或法律审核通过。"
    ),
    "pipeline_complete": "处理完成。输出：{outputs}",
    "pipeline_partial": (
        "处理已部分完成。输出：{outputs}；失败：{failed}。{details}"
    ),
    "pipeline_cancelled": "处理已停止。已保留完成的输出：{outputs}",
    "pipeline_setup_failed": "无法开始处理：{error}",
    "encoder_lossless": "FFV1 无损母版（CPU）",
    "output_quality_label": "输出质量",
    "output_quality_info": (
        "默认使用高质量。未检测到水印的视频会直接保留，不重新编码。无损母版"
        "以 FFV1/MKV 保存编辑后的帧，文件可能非常大。所有配置均不会放大视频。"
    ),
    "quality_balanced": "均衡 — 更小、更快（有损）",
    "quality_source_faithful": "高质量 — 推荐（仍为有损）",
    "quality_lossless_master": "无损母版 — FFV1/MKV（非常大）",
    "select_heading": "### 📤 选择视频",
    "select_help": (
        "使用**浏览并添加视频**打开 Windows 多文件选择器（Ctrl/Shift 可多选），"
        "再次点击可继续添加，也可将多个视频拖入列表。"
    ),
    "browse_button": "📁 浏览并添加视频",
    "selected_videos_label": "已选视频",
    "process_button": "🚀 处理已选视频",
    "status_label": "处理状态",
    "output_folder_label": "输出文件夹",
    "completed_outputs_label": "已完成视频 — 可立即使用",
    "instructions": (
        "---\n### 📝 使用方式\n"
        "1. 选择一个或多个 MP4、MOV、AVI 或 MKV 视频\n"
        "2. 保持**移除水印**开启（默认）以移除 Sora 水印；如仅需 NVIDIA 处理则关闭\n"
        "3. 移除水印时，选择引擎、遮罩覆盖范围与输出质量\n"
        "4. 独立启用 NVIDIA 降噪、去模糊、放大或其组合\n"
        "5. 只需启动一次队列；视频会逐个处理，以保持 GPU 稳定\n"
        "6. 结果会立即显示，并使用 `*_clean`、`*_dn`、`*_db`、`*_up` 等短阶段"
        "后缀；完整组合最多为 `*_clean_dn_db_up`，保存在所列输出文件夹中\n\n"
        "**无需 ZIP 步骤：**结果始终为独立视频文件。"
    ),
    "footer": (
        "---\n"
        "原始 SoraWatermarkCleaner 项目由 "
        "[linkedlist771](https://github.com/linkedlist771) 创建 · "
        "FrameMend Portable 由 **Andrei Pemberton** "
        "([@andreipemberton](https://github.com/andreipemberton)) 维护并发布 · "
        "AI 编程协作者：**Coda Lilitari**(GitHub: [CodaLilitari](https://github.com/CodaLilitari))· "
        "[FrameMend Portable 仓库]"
        "(https://github.com/CodaLilitari/framemend-portable)\n\n"
        "本项目为独立社区分支，与 linkedlist771、OpenAI 或 NVIDIA 无隶属关系，"
        "也未获其认可。"
    ),
    "phase_detect": "🔍 正在检测水印",
    "phase_remove": "🧹 正在移除水印",
    "phase_audio": "🎵 正在保留音频与元数据",
    "progress_start": "🚀 正在开始视频 {index}/{total}：{name}",
    "progress_complete": "✅ 队列完成",
    "no_videos": "⚠️ 请先选择一个或多个视频。",
    "queue_start_failed": "❌ 无法启动处理队列：{error}",
    "queue_ready": (
        "⏳ 已将 {total} 个视频加入队列。完成的文件会逐个显示在下方。\n"
        "📂 输出文件夹：{folder}"
    ),
    "item_complete": (
        "✅ 已完成 {index}/{total}：{output}\n完成 {completed}；失败 {failed}。"
    ),
    "item_audio_warning": (
        "⚠️ 已完成 {index}/{total}：{output}（视频已清理，但音频合并失败）。\n"
        "完成 {completed}；失败 {failed}。"
    ),
    "item_failed": (
        "❌ 失败 {index}/{total}：{name}：{error}\n"
        "完成 {completed}；失败 {failed}。队列将继续。"
    ),
    "batch_summary": "✅ 已完成 {completed}/{total} 个视频。",
    "batch_failures": "❌ 失败 {count} 项：{details}",
    "batch_warnings": "⚠️ 警告：{details}",
    "audio_warning_detail": "{name}：音频合并失败",
    "single_missing": "⚠️ 请先选择视频。",
    "single_success": "✅ 已保存：{output}",
    "single_audio_warning": (
        "⚠️ 水印已移除，但音频合并失败。仅含清理后视频的结果位于 {output}。"
    ),
    "single_failed": "❌ 处理视频时出错：{error}",
    "noncommercial_accept_label": (
        "我了解 E2FGVI-HQ、ProPainter 及 DiffuEraser 的 ProPainter 先验仅限"
        "非商业用途"
    ),
    "noncommercial_accept_info": (
        "仅在准备 ProPainter 或 DiffuEraser 时需要确认。已验证的模型包会按需下载。"
    ),
    "noncommercial_accept_error": (
        "准备 {backend} 前，请审阅并接受模型的非商业条款。"
    ),
    "model_setup_progress": "正在准备 {backend}：{artifact}（{percent}%）",
    "mask_coverage_label": "遮罩覆盖范围",
    "mask_coverage_info": (
        "控制检测到的水印框如何跨帧稳定，并在修复前扩展。推荐标准模式。"
        "更宽模式可捕获顽固边缘，但会重建更多源图像。"
    ),
    "mask_coverage_conservative": "保守 — 保留更多源图像",
    "mask_coverage_standard": "标准 — 推荐",
    "mask_coverage_wider": "更宽 — 加强边缘覆盖",
    "watermark_removal_label": "移除水印",
    "watermark_removal_info": (
        "默认开启，用于移除 Sora 水印。关闭后可仅运行可选 NVIDIA 清理、放大或"
        "两者。源文件绝不会被覆盖。"
    ),
    "processing_action_required": "请启用水印移除、NVIDIA 清理或 NVIDIA 放大。",
    "runtime_upscale_only": (
        "**加速：** {device} | 水印移除：关闭 | 仅 NVIDIA 处理"
    ),
    "runtime_no_processing": (
        "**加速：** {device} | 水印移除：关闭 | NVIDIA 处理：关闭 — "
        "请至少选择一项操作"
    ),
    "postprocess_label": "可选后处理",
    "postprocess_info": (
        "可选 NVIDIA 清理在原分辨率下执行；可选放大随后执行并保持宽高比。"
        "只有同时启用水印移除和 **保留去水印母版** 时，原生 `*_clean` 母版才会继续可用。首次使用会在你"
        "接受 NVIDIA 单独条款后下载固定的 NVIDIA VFX 运行时。"
    ),
    "postprocess_none": "无 — 不进行 NVIDIA 处理",
    "postprocess_nvidia": "NVIDIA 视频清理和/或放大（CUDA）",
    "nvidia_cleanup_label": "NVIDIA 清理",
    "nvidia_cleanup_info": (
        "放大前可选的同分辨率处理。降噪可减少压缩噪声；去模糊可恢复边缘清晰度。"
    ),
    "nvidia_strength_label": "清理强度",
    "nvidia_strength_info": "控制所选同分辨率清理效果。建议默认使用低强度。",
    "nvidia_upscale_label": "使用 NVIDIA 放大",
    "nvidia_upscale_info": (
        "可选择在清理后放大视频并保持宽高比。不会保存清理中间文件。"
    ),
    "preserve_clean_master_label": "保留去水印母版",
    "preserve_clean_master_info": (
        "默认开启。除 NVIDIA 衍生结果外，同时保留原生 `*_clean` 结果。关闭后，"
        "仅在衍生结果验证成功，且新的强校验确认生成的清理文件未被更改后才删除它。"
        "用户替换或编辑过的文件永不删除；失败、取消或 NVIDIA 致命设置错误时，保留并显示可恢复的已验证回退文件。"
    ),
    "nvidia_target_label": "NVIDIA 放大目标",
    "nvidia_target_info": (
        "选择保持宽高比的 FHD、QHD、UHD 范围或明确倍数。NVIDIA VFX 最高支持 4x。"
    ),
    "nvidia_target_fhd": "FHD — 限定在 1920×1080 内",
    "nvidia_target_qhd": "QHD — 限定在 2560×1440 内",
    "nvidia_target_uhd": "UHD — 限定在 3840×2160 内（默认）",
    "nvidia_target_scale_1_5x": "1.5x",
    "nvidia_target_scale_2x": "2x",
    "nvidia_target_scale_3x": "3x",
    "nvidia_target_scale_4x": "4x（最大）",
    "nvidia_quality_label": "NVIDIA 质量",
    "nvidia_quality_info": (
        "Standard High 是常见源视频的推荐默认值。Standard Ultra 提供最高标准模式"
        "质量。Clean-source High 与 Ultra 是面向已清理高码率源的独立模式。"
    ),
    "nvidia_quality_standard_high": "Standard High — 推荐",
    "nvidia_quality_standard_ultra": "Standard Ultra — 最高标准质量",
    "nvidia_quality_clean_high": "Clean High — 推荐",
    "nvidia_quality_clean_ultra": "Clean Ultra — 最高细节",
    "nvidia_quality_compressed": "压缩素材 — 抑制伪影",
    "nvidia_cleanup_off": "关闭 — 不清理",
    "nvidia_cleanup_denoise": "降噪 — 减少压缩噪声",
    "nvidia_cleanup_deblur": "去模糊 — 恢复边缘清晰度",
    "nvidia_strength_low": "低",
    "nvidia_strength_medium": "中",
    "nvidia_strength_high": "高",
    "nvidia_strength_ultra": "超高",
    "nvidia_codec_auto": "自动 — 4K 以内使用 H.264；4K 以上使用 HEVC",
    "nvidia_codec_h264": "H.264 — 广泛兼容",
    "nvidia_codec_hevc": "HEVC — 更高分辨率",
    "nvidia_codec_label": "NVIDIA 输出编解码器",
    "nvidia_codec_info": (
        "当输出的两个尺寸都不超过 4096 像素时，自动模式使用 H.264；"
        "任一尺寸超过 4096 时使用 HEVC。"
    ),
    "nvidia_terms_accept_label": (
        "我接受此可选下载所适用的 NVIDIA Software License Agreement、"
        "AI Product Terms 与 Open Model License"
    ),
    "nvidia_terms_accept_info": (
        "首次使用前必须确认。固定的 NVIDIA VFX 0.1.0.1 wheel（下载约 468 MiB；"
        "安装约 793 MiB）仅存放在 user_data 下，不包含在任何便携 ZIP 中。请查阅 "
        "[NVIDIA Software License Agreement]"
        "(https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/)、"
        "[AI Product Terms]"
        "(https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)"
        "和 [Open Model License]"
        "(https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)。"
    ),
    "nvidia_terms_accept_error": (
        "安装或使用 NVIDIA 清理或放大前，请接受 NVIDIA 的单独条款。"
    ),
    "runtime_postprocess": " | 后处理：{postprocess}",
    "postprocess_none_status": "无",
    "postprocess_nvidia_ready": "NVIDIA 视频处理已就绪",
    "postprocess_nvidia_first_use": "NVIDIA 视频处理需要首次下载运行时",
    "postprocess_nvidia_unavailable": (
        "NVIDIA 视频处理不可用（需要 Windows x64、便携 CPython 3.13.15 与 "
        "NVIDIA CUDA）"
    ),
    "phase_release_cleaner": "正在释放水印移除模型",
    "phase_prepare_upscaler": "正在准备 NVIDIA 视频处理",
    "phase_upscale": "正在使用 NVIDIA Video Effects 处理",
    "upscale_phase_start": (
        "正在为 {total} 个符合条件的视频启动 NVIDIA 处理。所有输入文件保持不变。"
    ),
    "upscale_only_phase_start": (
        "水印移除已关闭。正在为 {total} 个符合条件的源视频启动 NVIDIA 处理。"
        "原文件保持不变。"
    ),
    "item_upscale_complete": (
        "NVIDIA 处理完成 {index}/{total}：{output}。输入文件已保留。"
    ),
    "item_upscale_failed": (
        "NVIDIA 处理失败 {index}/{total}：{name}：{error}。输入文件已保留。"
    ),
    "upscale_setup_failed": (
        "无法启动 NVIDIA 视频处理：{error}。所有输入文件保持不变。"
    ),
    "batch_upscale_summary": (
        "NVIDIA 处理已为 {total} 个符合条件的视频创建 {completed} 个衍生结果。"
    ),
    "batch_upscale_failures": "NVIDIA 处理失败 {count} 项：{details}",
    "upscale_skipped_resolution": (
        "{name}：已跳过 {width}x{height}；所选目标无法在不缩小的情况下放大；"
        "输入文件已保留"
    ),
    "nvidia_upscale_omitted_native": (
        "{name}：请求的目标无法放大 {width}x{height} 视频；将以原分辨率继续"
        "清理，不执行放大"
    ),
    "upscale_skipped_vfr": (
        "{name}：因时间轴似乎为可变帧率而跳过；输入文件已保留"
    ),
    "upscale_skipped_hdr": (
        "{name}：初始 NVIDIA 路径仅接受 SDR 8 位输入，已跳过；输入文件已保留"
    ),
    "upscale_skipped_rotation": (
        "{name}：使用了旋转/显示矩阵元数据，已跳过；输入文件已保留"
    ),
    "upscale_skipped_sar": (
        "{name}：使用非方形像素（{sar}），已跳过；输入文件已保留"
    ),
    "upscale_mux_warning": (
        "{name}：NVIDIA 处理完成，但存在流保留警告：{details}"
    ),
    "stop_button": "停止当前批次",
    "stopping_button": "正在停止…",
    "cancel_requested": "已请求停止。当前操作将在下一个安全点停止。",
    "batch_cancelled": "用户已停止批次；完成的输出与输入文件均已保留。",
    "recovery_heading": "### 恢复中断的批次",
    "recovery_help": (
        "上一个批次仍有未完成工作。恢复必须手动启动：完成的文件会重新验证，"
        "只重试待处理或中断的阶段。"
    ),
    "recovery_setting_on": "开启",
    "recovery_setting_off": "关闭",
    "recovery_settings_summary": (
        "**已恢复的设置（本次恢复中固定）：** {pending}/{total} 项待处理；"
        "水印={watermark}；清理器={cleaner}；输出={output_quality}；遮罩={mask}；"
        "降噪={denoise}；去模糊={deblur}；放大={upscale}；放大模型="
        "{upscale_quality}；编解码器={codec}；清理母版={clean_master}。"
    ),
    "recovery_requirements_summary": (
        "**本次恢复需要重新确认：** {requirements}。这些确认仅适用于本次运行，"
        "不会更改已恢复的处理设置。"
    ),
    "recovery_requirement_noncommercial": "非商业模型条款",
    "recovery_requirement_nvidia": "NVIDIA VFX 条款",
    "recovery_requirement_unresolved": "未解决许可证警告",
    "recovery_requirements_none": "无需",
    "recovery_details_failed": "无法读取所选批次的设置：{error}",
    "recovery_select_label": "可恢复批次",
    "recovery_choice": (
        "{batch_id} · 更新于 {updated_at} · {pending}/{total} 项待处理"
    ),
    "recovery_resume_button": "恢复所选批次",
    "recovery_dismiss_button": "忽略",
    "recovery_none": "没有可恢复的批次。",
    "recovery_resume_ready": (
        "正在恢复 {folder} 中的 {total} 个视频。完成的文件已重新验证；"
        "只会运行未完成的工作。"
    ),
    "recovery_validation_progress": (
        "正在验证完成的输出：{completed}/{total}"
    ),
    "recovery_already_active": "另一个恢复任务已在运行",
    "recovery_more_failures": "+{count} 项；请查看 batch_state.json",
    "recovery_resume_failed": "无法恢复批次：{error}",
    "recovery_source_changed": (
        "{name}：源文件缺失或已更改；请先恢复原文件，再继续此项"
    ),
    "recovery_dismissed": "恢复记录已忽略。现有文件未被删除。",
}


_TRADITIONAL_CHINESE = {'language_label': '語言',
 'header': '# 🎬 FrameMend Portable\n'
           '### Windows 版 Sora 水印移除工具——可移除水印、降噪、去模糊、放大影片，或為單個影片及整批影片組合這些步驟\n'
           '\n'
           '水印移除預設開啟並儲存 `<原檔名>_clean`。獨立的 NVIDIA '
           '控制元件可在原解析度下清理、放大，或同時執行兩者，無論是否移除水印。每個完成的結果都會立即顯示在所列輸出資料夾中。',
 'runtime': '**加速：** {device} | YOLO {detector_precision} 批次 {detector_batch} | '
            '已選後端：{backend} | {encoder}',
 'backend_lama_ready': 'LaMa FP32 批次 {batch}',
 'backend_e2fgvi_ready': 'E2FGVI-HQ {precision}',
 'backend_e2fgvi_unavailable': 'E2FGVI-HQ 不可用（需要 CUDA）',
 'backend_propainter_ready': 'ProPainter 可用（CUDA；模型按需下載）',
 'backend_propainter_unavailable': 'ProPainter 不可用（需要 CUDA）',
 'backend_diffueraser_ready': 'DiffuEraser 可用（實驗性；按需下載；速度極慢）',
 'backend_diffueraser_unavailable': 'DiffuEraser 不可用（需要 CUDA）',
 'cuda_required_error': '{backend} 需要支援 CUDA 的 NVIDIA GPU。若要使用較慢的 CPU 後備方案，請選擇 LaMa。',
 'cleaning_mode_label': '清理模式',
 'cleaning_mode_info': 'LaMa 最快，並提供較慢的 CPU 後備方案。E2FGVI-HQ 需要 NVIDIA CUDA '
                       'GPU，並利用相鄰幀減少閃爍。ProPainter 是高品質時序方案。DiffuEraser '
                       '仍屬實驗性且速度極慢。大型模型均按需下載。E2FGVI-HQ、ProPainter 及 DiffuEraser 的 '
                       'ProPainter 先驗僅限非商業用途。',
 'mode_lama': '快速 — LaMa',
 'mode_e2fgvi': '時序品質 — E2FGVI-HQ（需要 CUDA，較慢）',
 'mode_propainter': '高品質 — ProPainter（CUDA；按需模型）',
 'mode_diffueraser': '實驗性 — DiffuEraser（CUDA；按需；速度極慢）',
 'nvidia_denoise_enabled_label': '使用 NVIDIA 降噪',
 'nvidia_denoise_enabled_info': '可選的同解析度噪聲與壓縮偽影抑制。若啟用去模糊和放大，此步驟會先執行。',
 'nvidia_denoise_strength_label': '降噪強度',
 'nvidia_denoise_strength_info': '建議預設使用低強度。更高強度可能會柔化有意保留的顆粒與細微紋理。',
 'nvidia_deblur_enabled_label': '使用 NVIDIA 去模糊',
 'nvidia_deblur_enabled_info': '可選的同解析度邊緣清晰度恢復。啟用時會在降噪之後、放大之前執行。',
 'nvidia_deblur_strength_label': '去模糊強度',
 'nvidia_deblur_strength_info': '建議預設使用低強度。更高強度可能在壓縮素材上產生光暈或振鈴。',
 'nvidia_cleanup_chain_warning': '警告——高階清理鏈：先降噪，再去模糊，最後按需放大。同時使用兩種清理效果可能過度處理細微紋理；請先將兩者都設為低。',
 'technical_license_warning': '### 技術許可證警告\n'
                              '本元件審計是技術文件，不是法律意見。部分檢測器與模型條目仍未解決。確認此警告僅記錄你已知悉；它不會授予許可、解決許可證問題或授權任何用途。',
 'unresolved_license_accept_label': '我瞭解部分檢測器與模型的許可證問題仍未解決',
 'unresolved_license_accept_info': '這包括當前檢測器權重，以及在適用情況下記錄的 LaMa、PCM 與 SPyNet 來源問題。請查閱 '
                                   'THIRD_PARTY_COMPONENTS.json 和 '
                                   'THIRD_PARTY_NOTICES.md。勾選此框並不代表獲得許可或法律審核通過。',
 'pipeline_complete': '處理完成。輸出：{outputs}',
 'pipeline_partial': '處理已部分完成。輸出：{outputs}；失敗：{failed}。{details}',
 'pipeline_cancelled': '處理已停止。已保留完成的輸出：{outputs}',
 'pipeline_setup_failed': '無法開始處理：{error}',
 'encoder_lossless': 'FFV1 無損母版（CPU）',
 'output_quality_label': '輸出品質',
 'output_quality_info': '預設使用高品質。未檢測到水印的影片會直接保留，不重新編碼。無損母版以 FFV1/MKV '
                        '儲存編輯後的幀，檔案可能非常大。所有配置均不會放大影片。',
 'quality_balanced': '均衡 — 更小、更快（有損）',
 'quality_source_faithful': '高品質 — 推薦（仍為有損）',
 'quality_lossless_master': '無損母版 — FFV1/MKV（非常大）',
 'select_heading': '### 📤 選擇影片',
 'select_help': '使用**瀏覽並新增影片**開啟 Windows 多檔案選擇器（Ctrl/Shift 可多選），再次點選可繼續新增，也可將多個影片拖入列表。',
 'browse_button': '📁 瀏覽並新增影片',
 'selected_videos_label': '已選影片',
 'process_button': '🚀 處理已選影片',
 'status_label': '處理狀態',
 'output_folder_label': '輸出資料夾',
 'completed_outputs_label': '已完成影片 — 可立即使用',
 'instructions': '---\n'
                 '### 📝 使用方式\n'
                 '1. 選擇一個或多個 MP4、MOV、AVI 或 MKV 影片\n'
                 '2. 保持**移除水印**開啟（預設）以移除 Sora 水印；如僅需 NVIDIA 處理則關閉\n'
                 '3. 移除水印時，選擇引擎、遮罩覆蓋範圍與輸出品質\n'
                 '4. 獨立啟用 NVIDIA 降噪、去模糊、放大或其組合\n'
                 '5. 只需啟動一次佇列；影片會逐個處理，以保持 GPU 穩定\n'
                 '6. 結果會立即顯示，並使用 `*_clean`、`*_dn`、`*_db`、`*_up` 等短階段字尾；'
                 '完整組合最多為 `*_clean_dn_db_up`，儲存在所列輸出資料夾中\n'
                 '\n'
                 '**無需 ZIP 步驟：**結果始終為獨立影片檔案。',
 'footer': '---\n'
           '原始 SoraWatermarkCleaner 專案由 '
           '[linkedlist771](https://github.com/linkedlist771) 建立 · FrameMend Portable '
           '由 **Andrei Pemberton** '
           '([@andreipemberton](https://github.com/andreipemberton)) 維護併發布 · AI '
           '程式設計協作者：**Coda Lilitari**(GitHub: [CodaLilitari](https://github.com/CodaLilitari))· [FrameMend Portable '
           '儲存庫](https://github.com/CodaLilitari/framemend-portable)\n'
           '\n'
           '本專案為獨立社群分支，與 linkedlist771、OpenAI 或 NVIDIA 無隸屬關係，也未獲其認可。',
 'phase_detect': '🔍 正在檢測水印',
 'phase_remove': '🧹 正在移除水印',
 'phase_audio': '🎵 正在保留音訊與後設資料',
 'progress_start': '🚀 正在開始影片 {index}/{total}：{name}',
 'progress_complete': '✅ 佇列完成',
 'no_videos': '⚠️ 請先選擇一個或多個影片。',
 'queue_start_failed': '❌ 無法啟動處理佇列：{error}',
 'queue_ready': '⏳ 已將 {total} 個影片加入佇列。完成的檔案會逐個顯示在下方。\n📂 輸出資料夾：{folder}',
 'item_complete': '✅ 已完成 {index}/{total}：{output}\n完成 {completed}；失敗 {failed}。',
 'item_audio_warning': '⚠️ 已完成 {index}/{total}：{output}（影片已清理，但音訊合併失敗）。\n'
                       '完成 {completed}；失敗 {failed}。',
 'item_failed': '❌ 失敗 {index}/{total}：{name}：{error}\n'
                '完成 {completed}；失敗 {failed}。佇列將繼續。',
 'batch_summary': '✅ 已完成 {completed}/{total} 個影片。',
 'batch_failures': '❌ 失敗 {count} 項：{details}',
 'batch_warnings': '⚠️ 警告：{details}',
 'audio_warning_detail': '{name}：音訊合併失敗',
 'single_missing': '⚠️ 請先選擇影片。',
 'single_success': '✅ 已儲存：{output}',
 'single_audio_warning': '⚠️ 水印已移除，但音訊合併失敗。僅含清理後影片的結果位於 {output}。',
 'single_failed': '❌ 處理影片時出錯：{error}',
 'noncommercial_accept_label': '我瞭解 E2FGVI-HQ、ProPainter 及 DiffuEraser 的 ProPainter '
                               '先驗僅限非商業用途',
 'noncommercial_accept_info': '僅在準備 ProPainter 或 DiffuEraser 時需要確認。已驗證的模型包會按需下載。',
 'noncommercial_accept_error': '準備 {backend} 前，請審閱並接受模型的非商業條款。',
 'model_setup_progress': '正在準備 {backend}：{artifact}（{percent}%）',
 'mask_coverage_label': '遮罩覆蓋範圍',
 'mask_coverage_info': '控制檢測到的水印框如何跨幀穩定，並在修復前擴充。推薦標準模式。更寬模式可捕捉頑固邊緣，但會重建更多來源影像。',
 'mask_coverage_conservative': '保守 — 保留更多來源影像',
 'mask_coverage_standard': '標準 — 推薦',
 'mask_coverage_wider': '更寬 — 加強邊緣覆蓋',
 'watermark_removal_label': '移除水印',
 'watermark_removal_info': '預設開啟，用於移除 Sora 水印。關閉後可僅執行可選 NVIDIA 清理、放大或兩者。原始檔絕不會被覆蓋。',
 'processing_action_required': '請啟用水印移除、NVIDIA 清理或 NVIDIA 放大。',
 'runtime_upscale_only': '**加速：** {device} | 水印移除：關閉 | 僅 NVIDIA 處理',
 'runtime_no_processing': '**加速：** {device} | 水印移除：關閉 | NVIDIA 處理：關閉 — 請至少選擇一項操作',
 'postprocess_label': '可選後處理',
 'postprocess_info': '可選 NVIDIA 清理在原解析度下執行；可選放大隨後執行並保持寬高比。只有同時啟用水印移除和 **保留去水印母版** 時，原生 '
                     '`*_clean` 母版才會繼續可用。首次使用會在你接受 NVIDIA 單獨條款後下載固定的 NVIDIA VFX 執行時。',
 'postprocess_none': '無 — 不進行 NVIDIA 處理',
 'postprocess_nvidia': 'NVIDIA 影片清理和/或放大（CUDA）',
 'nvidia_cleanup_label': 'NVIDIA 清理',
 'nvidia_cleanup_info': '放大前可選的同解析度處理。降噪可減少壓縮噪聲；去模糊可恢復邊緣清晰度。',
 'nvidia_strength_label': '清理強度',
 'nvidia_strength_info': '控制所選同解析度清理效果。建議預設使用低強度。',
 'nvidia_upscale_label': '使用 NVIDIA 放大',
 'nvidia_upscale_info': '可選擇在清理後放大影片並保持寬高比。不會儲存清理中間檔案。',
 'preserve_clean_master_label': '保留去水印母版',
 'preserve_clean_master_info': '預設開啟。除 NVIDIA 衍生結果外，同時保留原生 `*_clean` '
                               '結果。關閉後，僅在衍生結果驗證成功，且新的強校驗確認生成的清理檔案未被更改後才刪除它。'
                               '使用者替換或編輯過的檔案永不刪除；失敗、取消或 NVIDIA 致命設定錯誤時，保留並顯示可恢復的已驗證回退檔案。',
 'nvidia_target_label': 'NVIDIA 放大目標',
 'nvidia_target_info': '選擇保持寬高比的 FHD、QHD、UHD 範圍或明確倍數。NVIDIA VFX 最高支援 4x。',
 'nvidia_target_fhd': 'FHD — 限定在 1920×1080 內',
 'nvidia_target_qhd': 'QHD — 限定在 2560×1440 內',
 'nvidia_target_uhd': 'UHD — 限定在 3840×2160 內（預設）',
 'nvidia_target_scale_1_5x': '1.5x',
 'nvidia_target_scale_2x': '2x',
 'nvidia_target_scale_3x': '3x',
 'nvidia_target_scale_4x': '4x（最大）',
 'nvidia_quality_label': 'NVIDIA 品質',
 'nvidia_quality_info': 'Standard High 是常見源影片的推薦預設值。Standard Ultra '
                        '提供最高標準模式品質。Clean-source High 與 Ultra 是面向已清理高位元速率來源的獨立模式。',
 'nvidia_quality_standard_high': 'Standard High — 推薦',
 'nvidia_quality_standard_ultra': 'Standard Ultra — 最高標準品質',
 'nvidia_quality_clean_high': 'Clean High — 推薦',
 'nvidia_quality_clean_ultra': 'Clean Ultra — 最高細節',
 'nvidia_quality_compressed': '壓縮素材 — 抑制偽影',
 'nvidia_cleanup_off': '關閉 — 不清理',
 'nvidia_cleanup_denoise': '降噪 — 減少壓縮噪聲',
 'nvidia_cleanup_deblur': '去模糊 — 恢復邊緣清晰度',
 'nvidia_strength_low': '低',
 'nvidia_strength_medium': '中',
 'nvidia_strength_high': '高',
 'nvidia_strength_ultra': '超高',
 'nvidia_codec_auto': '自動 — 4K 以內使用 H.264；4K 以上使用 HEVC',
 'nvidia_codec_h264': 'H.264 — 廣泛相容',
 'nvidia_codec_hevc': 'HEVC — 更高解析度',
 'nvidia_codec_label': 'NVIDIA 輸出編解碼器',
 'nvidia_codec_info': '當輸出的兩個尺寸都不超過 4096 畫素時，自動模式使用 H.264；任一尺寸超過 4096 時使用 HEVC。',
 'nvidia_terms_accept_label': '我接受此可選下載所適用的 NVIDIA Software License Agreement、AI '
                              'Product Terms 與 Open Model License',
 'nvidia_terms_accept_info': '首次使用前必須確認。固定的 NVIDIA VFX 0.1.0.1 wheel（下載約 468 MiB；安裝約 '
                             '793 MiB）僅存放在 user_data 下，不包含在任何便攜 ZIP 中。請查閱 [NVIDIA '
                             'Software License '
                             'Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/)、[AI '
                             'Product '
                             'Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)和 '
                             '[Open Model '
                             'License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)。',
 'nvidia_terms_accept_error': '安裝或使用 NVIDIA 清理或放大前，請接受 NVIDIA 的單獨條款。',
 'runtime_postprocess': ' | 後處理：{postprocess}',
 'postprocess_none_status': '無',
 'postprocess_nvidia_ready': 'NVIDIA 影片處理已就緒',
 'postprocess_nvidia_first_use': 'NVIDIA 影片處理需要首次下載執行時',
 'postprocess_nvidia_unavailable': 'NVIDIA 影片處理不可用（需要 Windows x64、便攜 CPython 3.13.15 與 '
                                   'NVIDIA CUDA）',
 'phase_release_cleaner': '正在釋放水印移除模型',
 'phase_prepare_upscaler': '正在準備 NVIDIA 影片處理',
 'phase_upscale': '正在使用 NVIDIA Video Effects 處理',
 'upscale_phase_start': '正在為 {total} 個符合條件的影片啟動 NVIDIA 處理。所有輸入檔案保持不變。',
 'upscale_only_phase_start': '水印移除已關閉。正在為 {total} 個符合條件的源影片啟動 NVIDIA 處理。原檔案保持不變。',
 'item_upscale_complete': 'NVIDIA 處理完成 {index}/{total}：{output}。輸入檔案已保留。',
 'item_upscale_failed': 'NVIDIA 處理失敗 {index}/{total}：{name}：{error}。輸入檔案已保留。',
 'upscale_setup_failed': '無法啟動 NVIDIA 影片處理：{error}。所有輸入檔案保持不變。',
 'batch_upscale_summary': 'NVIDIA 處理已為 {total} 個符合條件的影片建立 {completed} 個衍生結果。',
 'batch_upscale_failures': 'NVIDIA 處理失敗 {count} 項：{details}',
 'upscale_skipped_resolution': '{name}：已跳過 {width}x{height}；所選目標無法在不縮小的情況下放大；輸入檔案已保留',
 'nvidia_upscale_omitted_native': '{name}：請求的目標無法放大 {width}x{height} '
                                  '影片；將以原解析度繼續清理，不執行放大',
 'upscale_skipped_vfr': '{name}：因時間軸似乎為可變幀率而跳過；輸入檔案已保留',
 'upscale_skipped_hdr': '{name}：初始 NVIDIA 路徑僅接受 SDR 8 位輸入，已跳過；輸入檔案已保留',
 'upscale_skipped_rotation': '{name}：使用了旋轉/顯示矩陣後設資料，已跳過；輸入檔案已保留',
 'upscale_skipped_sar': '{name}：使用非方形畫素（{sar}），已跳過；輸入檔案已保留',
 'upscale_mux_warning': '{name}：NVIDIA 處理完成，但存在流保留警告：{details}',
 'stop_button': '停止當前批次',
 'stopping_button': '正在停止…',
 'cancel_requested': '已請求停止。當前操作將在下一個安全點停止。',
 'batch_cancelled': '使用者已停止批次；完成的輸出與輸入檔案均已保留。',
 'recovery_heading': '### 恢復中斷的批次',
 'recovery_help': '上一個批次仍有未完成工作。恢復必須手動啟動：完成的檔案會重新驗證，只重試待處理或中斷的階段。',
 'recovery_setting_on': '開啟',
 'recovery_setting_off': '關閉',
 'recovery_settings_summary': '**已恢復的設定（本次恢復中固定）：** {pending}/{total} '
                              '項待處理；水印={watermark}；清理器={cleaner}；輸出={output_quality}；遮罩={mask}；降噪={denoise}；去模糊={deblur}；放大={upscale}；放大模型={upscale_quality}；編解碼器={codec}；清理母版={clean_master}。',
 'recovery_requirements_summary': '**本次恢復需要重新確認：** '
                                  '{requirements}。這些確認僅適用於本次執行，不會更改已恢復的處理設定。',
 'recovery_requirement_noncommercial': '非商業模型條款',
 'recovery_requirement_nvidia': 'NVIDIA VFX 條款',
 'recovery_requirement_unresolved': '未解決許可證警告',
 'recovery_requirements_none': '無需',
 'recovery_details_failed': '無法讀取所選批次的設定：{error}',
 'recovery_select_label': '可恢復批次',
 'recovery_choice': '{batch_id} · 更新於 {updated_at} · {pending}/{total} 項待處理',
 'recovery_resume_button': '恢復所選批次',
 'recovery_dismiss_button': '忽略',
 'recovery_none': '沒有可恢復的批次。',
 'recovery_resume_ready': '正在恢復 {folder} 中的 {total} 個影片。完成的檔案已重新驗證；只會執行未完成的工作。',
 'recovery_validation_progress': '正在驗證完成的輸出：{completed}/{total}',
 'recovery_already_active': '另一個恢復任務已在執行',
 'recovery_more_failures': '+{count} 項；請檢視 batch_state.json',
 'recovery_resume_failed': '無法恢復批次：{error}',
 'recovery_source_changed': '{name}：原始檔缺失或已更改；請先恢復原檔案，再繼續此項',
 'recovery_dismissed': '恢復記錄已忽略。現有檔案未被刪除。'}
if set(_SIMPLIFIED_CHINESE) != set(ENGLISH):
    missing = sorted(set(ENGLISH) - set(_SIMPLIFIED_CHINESE))
    extra = sorted(set(_SIMPLIFIED_CHINESE) - set(ENGLISH))
    raise RuntimeError(
        "Chinese translation table does not match English: "
        f"missing={missing}, extra={extra}"
    )

if set(_TRADITIONAL_CHINESE) != set(ENGLISH):
    missing = sorted(set(ENGLISH) - set(_TRADITIONAL_CHINESE))
    extra = sorted(set(_TRADITIONAL_CHINESE) - set(ENGLISH))
    raise RuntimeError(
        "Traditional Chinese translation table does not match English: "
        f"missing={missing}, extra={extra}"
    )

TRANSLATIONS["zh-Hans"] = _SIMPLIFIED_CHINESE
TRANSLATIONS["zh-Hant"] = _TRADITIONAL_CHINESE

_JAPANESE = {
    "language_label": "言語",
    "header": "# 🎬 FrameMend Portable\n### Windows向けSora透かし除去ツール — 1本の動画またはバッチ全体に対して、透かし除去、ノイズ・ぼけ軽減、アップスケール、または各処理の組み合わせを実行\n\n透かし除去は既定で有効で、`<元の名前>_clean` を保存します。独立したNVIDIA設定により、元の解像度でのクリーンアップ、アップスケール、またはその両方を、透かし除去の有無にかかわらず実行できます。完了した結果は、表示された出力フォルダーにすぐ現れます。",
    "runtime": "**アクセラレーション:** {device} | YOLO {detector_precision} バッチ {detector_batch} | 選択中のバックエンド: {backend} | {encoder}",
    "backend_lama_ready": "LaMa FP32 バッチ {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQは使用できません（CUDAが必要）",
    "backend_propainter_ready": "ProPainterを使用可能（CUDA、モデルは必要時にダウンロード）",
    "backend_propainter_unavailable": "ProPainterは使用できません（CUDAが必要）",
    "backend_diffueraser_ready": "DiffuEraserを使用可能（実験的、オンデマンド、非常に低速）",
    "backend_diffueraser_unavailable": "DiffuEraserは使用できません（CUDAが必要）",
    "cuda_required_error": "{backend}にはCUDA対応NVIDIA GPUが必要です。低速なCPUフォールバックを使うにはLaMaを選択してください。",
    "cleaning_mode_label": "除去モード",
    "cleaning_mode_info": "LaMaが最速で、低速なCPUフォールバックもあります。E2FGVI-HQにはNVIDIA CUDA GPUが必要で、隣接フレームを使ってちらつきを抑えます。ProPainterは高品質な時間軸処理です。DiffuEraserは実験的で非常に低速です。大容量モデルは必要時にダウンロードされます。E2FGVI-HQ、ProPainter、およびDiffuEraserのProPainter priorは非商用利用に限られます。",
    "mode_lama": "高速 — LaMa",
    "mode_e2fgvi": "時間軸高品質 — E2FGVI-HQ（CUDA必須、低速）",
    "mode_propainter": "高品質 — ProPainter（CUDA、オンデマンドモデル）",
    "mode_diffueraser": "実験的 — DiffuEraser（CUDA、オンデマンド、非常に低速）",
    "nvidia_denoise_enabled_label": "NVIDIAでノイズ除去",
    "nvidia_denoise_enabled_info": "同じ解像度のままノイズと圧縮アーティファクトを軽減する任意処理です。ぼけ除去やアップスケールも有効な場合、その前に実行されます。",
    "nvidia_denoise_strength_label": "ノイズ除去の強度",
    "nvidia_denoise_strength_info": "「低」が推奨の既定値です。強い設定では意図的な粒状感や細かな質感が柔らかくなることがあります。",
    "nvidia_deblur_enabled_label": "NVIDIAでぼけ除去",
    "nvidia_deblur_enabled_info": "同じ解像度のまま輪郭を復元する任意処理です。ノイズ除去の後、アップスケールの前に実行されます。",
    "nvidia_deblur_strength_label": "ぼけ除去の強度",
    "nvidia_deblur_strength_info": "「低」が推奨の既定値です。圧縮素材で強い設定を使うと、ハローやリンギングが生じることがあります。",
    "nvidia_cleanup_chain_warning": "警告 — 高度なクリーンアップ連鎖: ノイズ除去、ぼけ除去、任意のアップスケールの順に実行します。両方のクリーンアップを使うと細かな質感が過処理になる場合があるため、それぞれ「低」から始めてください。",
    "technical_license_warning": "### 技術的なライセンス警告\nこのコンポーネント監査は技術文書であり、法的助言ではありません。一部の検出器およびモデル項目は未解決です。この警告への同意は認識を記録するだけで、許可の付与、ライセンス問題の解決、利用の承認にはなりません。",
    "unresolved_license_accept_label": "一部の検出器およびモデルのライセンスが未解決であることを理解しました",
    "unresolved_license_accept_info": "該当する場合、現在の検出器の重みと、文書化されたLaMa、PCM、SPyNetの来歴上の問題を含みます。THIRD_PARTY_COMPONENTS.jsonとTHIRD_PARTY_NOTICES.mdを確認してください。このチェックは許可または法的な承認ではありません。",
    "pipeline_complete": "処理が完了しました。出力: {outputs}",
    "pipeline_partial": "一部成功で処理が完了しました。出力: {outputs}、失敗: {failed}。{details}",
    "pipeline_cancelled": "処理を停止しました。完了済みの出力は保持されました: {outputs}",
    "pipeline_setup_failed": "処理を開始できませんでした: {error}",
    "encoder_lossless": "FFV1ロスレスマスター（CPU）",
    "output_quality_label": "出力品質",
    "output_quality_info": "高品質が既定です。透かしが検出されなかった動画は再エンコードせずに保持されます。ロスレスマスターは編集済みフレームをFFV1/MKVで保存するため、非常に大きくなる場合があります。どのプロファイルもアップスケールはしません。",
    "quality_balanced": "バランス — 小さく高速（非可逆）",
    "quality_source_faithful": "高品質 — 推奨（非可逆）",
    "quality_lossless_master": "ロスレスマスター — FFV1/MKV（非常に大きい）",
    "select_heading": "### 📤 動画を選択",
    "select_help": "**参照して動画を追加**でWindowsの複数ファイル選択を開きます（Ctrl/Shiftで複数選択）。もう一度クリックして追加するか、複数の動画をリストへドラッグしてください。",
    "browse_button": "📁 参照して動画を追加",
    "selected_videos_label": "選択した動画",
    "process_button": "🚀 選択した動画を処理",
    "status_label": "処理状況",
    "output_folder_label": "出力フォルダー",
    "completed_outputs_label": "完了した動画 — すぐに利用可能",
    "instructions": "---\n### 📝 使い方\n1. MP4、MOV、AVI、MKV動画を1本または複数選択\n2. Soraの透かしを除去するには、既定で有効な**透かしを除去**をそのままにします。NVIDIA処理だけを行うには無効にします\n3. 透かし除去では、エンジン、マスク範囲、出力品質を選択\n4. NVIDIAのノイズ除去、ぼけ除去、アップスケール、またはその組み合わせを個別に有効化\n5. キューを一度開始すると、GPUを安定して使うため動画を1本ずつ処理\n6. 結果は `*_clean`、`*_dn`、`*_db`、`*_up` などの短い接尾辞（全段階では `*_clean_dn_db_up`）で直ちに表示され、記載された出力フォルダーに残ります\n\n**ZIP処理はありません:** 結果は個別の動画ファイルとして残ります。",
    "footer": "---\n元のSoraWatermarkCleanerプロジェクト: [linkedlist771](https://github.com/linkedlist771) · FrameMend Portableの保守・リリース: **Andrei Pemberton**（[@andreipemberton](https://github.com/andreipemberton)） · AIコーディング協力者: **Coda Lilitari**(GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · [FrameMend Portableリポジトリ](https://github.com/CodaLilitari/framemend-portable)\n\n独立したコミュニティフォークであり、linkedlist771、OpenAI、NVIDIAとは提携しておらず、承認も受けていません。",
    "phase_detect": "🔍 透かしを検出中",
    "phase_remove": "🧹 透かしを除去中",
    "phase_audio": "🎵 音声とメタデータを保持中",
    "progress_start": "🚀 動画 {index}/{total} を開始: {name}",
    "progress_complete": "✅ キュー完了",
    "no_videos": "⚠️ 先に1本以上の動画を選択してください。",
    "queue_start_failed": "❌ 処理キューを開始できませんでした: {error}",
    "queue_ready": "⏳ {total}本の動画をキューに追加しました。完了したファイルが下に1本ずつ表示されます。\n📂 出力フォルダー: {folder}",
    "item_complete": "✅ 完了 {index}/{total}: {output}\n完了 {completed}、失敗 {failed}。",
    "item_audio_warning": "⚠️ 完了 {index}/{total}: {output}（映像は処理済みですが、音声の結合に失敗しました）。\n完了 {completed}、失敗 {failed}。",
    "item_failed": "❌ 失敗 {index}/{total}: {name}: {error}\n完了 {completed}、失敗 {failed}。キューを続行します。",
    "batch_summary": "✅ {total}本中{completed}本の動画が完了しました。",
    "batch_failures": "❌ 失敗 {count}: {details}",
    "batch_warnings": "⚠️ 警告: {details}",
    "audio_warning_detail": "{name}: 音声の結合に失敗",
    "single_missing": "⚠️ 先に動画を選択してください。",
    "single_success": "✅ 保存先: {output}",
    "single_audio_warning": "⚠️ 透かしは除去されましたが、音声の結合に失敗しました。映像のみの処理済み結果は {output} にあります。",
    "single_failed": "❌ 動画処理エラー: {error}",
    "noncommercial_accept_label": "E2FGVI-HQ、ProPainter、およびDiffuEraserのProPainter priorが非商用利用に限られることを理解しました",
    "noncommercial_accept_info": "ProPainterまたはDiffuEraserの準備時のみ必要です。検証済みモデルパックは必要時にダウンロードされます。",
    "noncommercial_accept_error": "{backend}を準備する前に、非商用モデルの条件を確認して同意してください。",
    "model_setup_progress": "{backend}を準備中: {artifact}（{percent}%）",
    "mask_coverage_label": "マスク範囲",
    "mask_coverage_info": "検出された透かしの枠をフレーム間で安定化し、修復前にどの程度広げるかを制御します。「標準」を推奨します。「広い」はしつこい輪郭を捉えますが、元画像のより広い領域を再構築します。",
    "mask_coverage_conservative": "控えめ — 元の映像をより多く保持",
    "mask_coverage_standard": "標準 — 推奨",
    "mask_coverage_wider": "広い — 輪郭をより強くカバー",
    "watermark_removal_label": "透かしを除去",
    "watermark_removal_info": "Soraの透かし除去用に既定で有効です。任意のNVIDIAクリーンアップ、アップスケール、またはその両方だけを実行するには無効にします。元ファイルは上書きされません。",
    "processing_action_required": "透かし除去、NVIDIAクリーンアップ、またはNVIDIAアップスケールを有効にしてください。",
    "runtime_upscale_only": "**アクセラレーション:** {device} | 透かし除去: オフ | NVIDIAのみの処理",
    "runtime_no_processing": "**アクセラレーション:** {device} | 透かし除去: オフ | NVIDIA処理: オフ — 少なくとも1つの処理を選択してください",
    "postprocess_label": "任意の後処理",
    "postprocess_info": "任意のNVIDIAクリーンアップは元の解像度で実行され、その後に任意のアップスケールが縦横比を保って実行されます。透かし除去が有効で「透かし除去マスターを保持」を選んだ場合、元解像度の `*_clean` マスターも利用できます。初回利用時は、NVIDIAの別途条件への同意後に固定バージョンのNVIDIA VFXランタイムをダウンロードします。",
    "postprocess_none": "なし — NVIDIA処理なし",
    "postprocess_nvidia": "NVIDIA動画クリーンアップ／アップスケール（CUDA）",
    "nvidia_cleanup_label": "NVIDIAクリーンアップ",
    "nvidia_cleanup_info": "アップスケール前の任意の同解像度処理です。ノイズ除去は圧縮ノイズを軽減し、ぼけ除去は輪郭の明瞭さを復元します。",
    "nvidia_strength_label": "クリーンアップ強度",
    "nvidia_strength_info": "選択した同解像度クリーンアップ効果を調整します。「低」が推奨の既定値です。",
    "nvidia_upscale_label": "NVIDIAでアップスケール",
    "nvidia_upscale_info": "クリーンアップ後に、縦横比を保ったまま動画を任意で拡大します。クリーンアップの中間ファイルは保存されません。",
    "preserve_clean_master_label": "透かし除去マスターを保持",
    "preserve_clean_master_info": "既定で有効です。NVIDIA派生結果に加えて、元解像度の `*_clean` 結果も保持します。無効にした場合、派生結果の検証に成功し、新たな厳格検証で生成された `*_clean` ファイルが変更されていないことを確認した後に限り、生成されたクリーン中間ファイルを削除します。ユーザーが置換または編集したファイルは削除しません。処理の失敗、キャンセル、またはNVIDIAの致命的なセットアップエラーが発生した場合は、検証済みのクリーン代替ファイルを表示し、復旧可能な状態で保持します。",
    "nvidia_target_label": "NVIDIAアップスケール目標",
    "nvidia_target_info": "縦横比を保つFHD、QHD、UHDの範囲、または倍率を選択します。NVIDIA VFXは最大4倍に対応します。",
    "nvidia_target_fhd": "FHD — 1920×1080以内",
    "nvidia_target_qhd": "QHD — 2560×1440以内",
    "nvidia_target_uhd": "UHD — 3840×2160以内（既定）",
    "nvidia_target_scale_1_5x": "1.5倍",
    "nvidia_target_scale_2x": "2倍",
    "nvidia_target_scale_3x": "3倍",
    "nvidia_target_scale_4x": "4倍（最大）",
    "nvidia_quality_label": "NVIDIA品質",
    "nvidia_quality_info": "通常の入力動画にはStandard Highが推奨の既定値です。Standard Ultraは標準モードの最高品質です。Clean-source HighとUltraは、既にクリーンな高ビットレート素材向けの別モードです。",
    "nvidia_quality_standard_high": "Standard High — 推奨",
    "nvidia_quality_standard_ultra": "Standard Ultra — 標準モードの最高品質",
    "nvidia_quality_clean_high": "Clean High — 推奨",
    "nvidia_quality_clean_ultra": "Clean Ultra — 最大ディテール",
    "nvidia_quality_compressed": "Compressed — アーティファクトを抑制",
    "nvidia_cleanup_off": "オフ — クリーンアップなし",
    "nvidia_cleanup_denoise": "ノイズ除去 — 圧縮ノイズを軽減",
    "nvidia_cleanup_deblur": "ぼけ除去 — 輪郭の明瞭さを復元",
    "nvidia_strength_low": "低",
    "nvidia_strength_medium": "中",
    "nvidia_strength_high": "高",
    "nvidia_strength_ultra": "最高",
    "nvidia_codec_auto": "自動 — 4K以下はH.264、4K超はHEVC",
    "nvidia_codec_h264": "H.264 — 幅広い互換性",
    "nvidia_codec_hevc": "HEVC — 高解像度向け",
    "nvidia_codec_label": "NVIDIA出力コーデック",
    "nvidia_codec_info": "自動では出力の両辺が4096ピクセル以下ならH.264、いずれかが4096を超える場合はHEVCを使います。",
    "nvidia_terms_accept_label": "この任意ダウンロードに関するNVIDIA Software License Agreement、AI Product Terms、Open Model Licenseに同意します",
    "nvidia_terms_accept_info": "初回利用前に必要です。固定版NVIDIA VFX 0.1.0.1 wheel（ダウンロード約468 MiB、インストール後約793 MiB）はuser_data内だけに保存され、どの portable ZIP にも含まれません。[NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/)、[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)、[Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)を確認してください。",
    "nvidia_terms_accept_error": "NVIDIAクリーンアップまたはアップスケールをインストール・使用する前に、NVIDIAの別途条件に同意してください。",
    "runtime_postprocess": " | 後処理: {postprocess}",
    "postprocess_none_status": "なし",
    "postprocess_nvidia_ready": "NVIDIA動画処理の準備完了",
    "postprocess_nvidia_first_use": "NVIDIA動画処理には初回ランタイムのダウンロードが必要です",
    "postprocess_nvidia_unavailable": "NVIDIA動画処理は使用できません（Windows x64、portable CPython 3.13.15、NVIDIA CUDAが必要）",
    "phase_release_cleaner": "透かし除去モデルを解放中",
    "phase_prepare_upscaler": "NVIDIA動画処理を準備中",
    "phase_upscale": "NVIDIA Video Effectsで処理中",
    "upscale_phase_start": "対象動画{total}本のNVIDIA処理を開始します。すべての入力ファイルは変更されません。",
    "upscale_only_phase_start": "透かし除去はオフです。対象の元動画{total}本にNVIDIA処理を開始します。元ファイルは変更されません。",
    "item_upscale_complete": "NVIDIA処理完了 {index}/{total}: {output}。入力ファイルは保持されました。",
    "item_upscale_failed": "NVIDIA処理失敗 {index}/{total}: {name}: {error}。入力ファイルは保持されました。",
    "upscale_setup_failed": "NVIDIA動画処理を開始できませんでした: {error}。すべての入力ファイルは変更されていません。",
    "batch_upscale_summary": "NVIDIA処理により対象{total}件中{completed}件の派生結果を作成しました。",
    "batch_upscale_failures": "NVIDIA処理の失敗 {count}: {details}",
    "upscale_skipped_resolution": "{name}: {width}x{height}では選択した目標が縮小なしに拡大できないためスキップしました。入力ファイルは保持されました",
    "nvidia_upscale_omitted_native": "{name}: 要求した目標では{width}x{height}の動画を拡大できないため、アップスケールせず元解像度のクリーンアップを続行します",
    "upscale_skipped_vfr": "{name}: タイミングが可変フレームレートと思われるためスキップしました。入力ファイルは保持されました",
    "upscale_skipped_hdr": "{name}: 初期NVIDIA経路はSDR 8ビット入力のみ対応するためスキップしました。入力ファイルは保持されました",
    "upscale_skipped_rotation": "{name}: 回転／表示マトリックスのメタデータを使用しているためスキップしました。入力ファイルは保持されました",
    "upscale_skipped_sar": "{name}: 非正方形ピクセル（{sar}）を使用しているためスキップしました。入力ファイルは保持されました",
    "upscale_mux_warning": "{name}: NVIDIA処理は完了しましたが、ストリーム保持の警告があります: {details}",
    "stop_button": "現在のバッチを停止",
    "stopping_button": "停止中…",
    "cancel_requested": "停止を要求しました。現在の処理は次の安全な地点で停止します。",
    "batch_cancelled": "ユーザーがバッチを停止しました。完了済み出力と入力ファイルは保持されました。",
    "recovery_heading": "### 中断したバッチを復旧",
    "recovery_help": "以前のバッチに未完了の処理があります。再開は手動です。完了済みファイルを再検証し、保留中または中断した段階だけを再試行します。",
    "recovery_setting_on": "オン",
    "recovery_setting_off": "オフ",
    "recovery_settings_summary": "**復元した設定（今回の再開では固定）:** {pending}/{total}件が保留中、透かし={watermark}、除去エンジン={cleaner}、出力={output_quality}、マスク={mask}、ノイズ除去={denoise}、ぼけ除去={deblur}、拡大={upscale}、拡大モデル={upscale_quality}、コーデック={codec}、クリーンマスター={clean_master}。",
    "recovery_requirements_summary": "**この再開で再同意が必要:** {requirements}。同意はこの実行に対して明示的に行われ、復元された処理設定は変更しません。",
    "recovery_requirement_noncommercial": "非商用モデル条件",
    "recovery_requirement_nvidia": "NVIDIA VFX条件",
    "recovery_requirement_unresolved": "未解決ライセンス警告",
    "recovery_requirements_none": "なし",
    "recovery_details_failed": "選択したバッチの設定を読み取れませんでした: {error}",
    "recovery_select_label": "復旧可能なバッチ",
    "recovery_choice": "{batch_id} · 更新 {updated_at} · 保留 {pending}/{total}",
    "recovery_resume_button": "選択したバッチを再開",
    "recovery_dismiss_button": "破棄",
    "recovery_none": "復旧可能なバッチはありません。",
    "recovery_resume_ready": "{folder}内の{total}本の動画を再開します。完了済みファイルを再検証し、未完了の処理だけを実行します。",
    "recovery_validation_progress": "完了済み出力を検証中: {completed}/{total}",
    "recovery_already_active": "別の復旧処理が既に実行中です",
    "recovery_more_failures": "ほか{count}件。batch_state.jsonを確認してください",
    "recovery_resume_failed": "バッチを再開できませんでした: {error}",
    "recovery_source_changed": "{name}: 元ファイルが見つからないか変更されています。この項目を再開する前に元ファイルを復元してください",
    "recovery_dismissed": "復旧記録を破棄しました。既存ファイルは削除されていません。",
}

if set(_JAPANESE) != set(ENGLISH):
    raise RuntimeError(
        "Japanese translation table does not match English: "
        f"missing={sorted(set(ENGLISH) - set(_JAPANESE))}, "
        f"extra={sorted(set(_JAPANESE) - set(ENGLISH))}"
    )
TRANSLATIONS["ja-JP"] = _JAPANESE

_SPANISH_LATAM = {
    "language_label": "Idioma",
    "header": "# 🎬 FrameMend Portable\n### Eliminador de marcas de agua de Sora para Windows: elimina marcas, reduce ruido o desenfoque, amplía o combina etapas en un video o lote completo\n\nLa eliminación de marcas está activada de forma predeterminada y guarda `<nombre-original>_clean`. Los controles NVIDIA independientes permiten limpiar en la resolución original, ampliar o hacer ambas cosas, con o sin eliminar la marca. Cada resultado terminado aparece de inmediato en la carpeta de salida indicada.",
    "runtime": "**Aceleración:** {device} | YOLO {detector_precision}, lote {detector_batch} | Motor seleccionado: {backend} | {encoder}",
    "backend_lama_ready": "LaMa FP32, lote {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQ no disponible (requiere CUDA)",
    "backend_propainter_ready": "ProPainter disponible (CUDA; descarga el modelo cuando se necesita)",
    "backend_propainter_unavailable": "ProPainter no disponible (requiere CUDA)",
    "backend_diffueraser_ready": "DiffuEraser disponible (experimental, bajo demanda y muy lento)",
    "backend_diffueraser_unavailable": "DiffuEraser no disponible (requiere CUDA)",
    "cuda_required_error": "{backend} requiere una GPU NVIDIA con CUDA. Selecciona LaMa para usar la alternativa más lenta por CPU.",
    "cleaning_mode_label": "Modo de eliminación",
    "cleaning_mode_info": "LaMa es el más rápido y tiene una alternativa más lenta por CPU. E2FGVI-HQ requiere una GPU NVIDIA CUDA y usa cuadros vecinos para reducir el parpadeo. ProPainter es la opción temporal de alta calidad. DiffuEraser es experimental y muy lento. Sus modelos grandes se descargan bajo demanda. E2FGVI-HQ, ProPainter y el prior de ProPainter de DiffuEraser son solo para uso no comercial.",
    "mode_lama": "Rápido — LaMa",
    "mode_e2fgvi": "Calidad temporal — E2FGVI-HQ (requiere CUDA, más lento)",
    "mode_propainter": "Alta calidad — ProPainter (CUDA; modelo bajo demanda)",
    "mode_diffueraser": "Experimental — DiffuEraser (CUDA; bajo demanda; muy lento)",
    "nvidia_denoise_enabled_label": "Reducir ruido con NVIDIA",
    "nvidia_denoise_enabled_info": "Reducción opcional de ruido y artefactos de compresión a la misma resolución. Se ejecuta antes de Quitar desenfoque y de la ampliación cuando esas etapas están activadas.",
    "nvidia_denoise_strength_label": "Intensidad de reducción de ruido",
    "nvidia_denoise_strength_info": "Baja es el valor predeterminado recomendado. Los valores más fuertes pueden suavizar el grano intencional y la textura fina.",
    "nvidia_deblur_enabled_label": "Quitar desenfoque con NVIDIA",
    "nvidia_deblur_enabled_info": "Restauración opcional de bordes a la misma resolución. Se ejecuta después de Reducir ruido y antes de ampliar cuando esas etapas están activadas.",
    "nvidia_deblur_strength_label": "Intensidad de enfoque",
    "nvidia_deblur_strength_info": "Baja es el valor predeterminado recomendado. Los valores más fuertes pueden producir halos o anillos en material comprimido.",
    "nvidia_cleanup_chain_warning": "Advertencia — cadena de limpieza avanzada: primero Reducir ruido, luego Quitar desenfoque y después la ampliación opcional. Usar ambos efectos puede procesar en exceso la textura fina; comienza con Baja en ambos.",
    "technical_license_warning": "### Advertencia técnica de licencias\nEsta auditoría de componentes es documentación técnica, no asesoría legal. Algunas entradas de detectores y modelos siguen sin resolverse. Aceptar esta advertencia solo registra que la conoces; no concede permiso, resuelve una licencia ni autoriza ningún uso.",
    "unresolved_license_accept_label": "Entiendo que algunas licencias de detectores y modelos siguen sin resolverse",
    "unresolved_license_accept_info": "Esto incluye los pesos actuales del detector y, cuando corresponda, las cuestiones documentadas de procedencia de LaMa, PCM y SPyNet. Consulta THIRD_PARTY_COMPONENTS.json y THIRD_PARTY_NOTICES.md. Marcar esta casilla no constituye permiso ni aprobación legal.",
    "pipeline_complete": "Procesamiento terminado. Salidas: {outputs}",
    "pipeline_partial": "Procesamiento terminado con éxito parcial. Salidas: {outputs}; fallas: {failed}. {details}",
    "pipeline_cancelled": "Procesamiento detenido. Se conservaron las salidas terminadas: {outputs}",
    "pipeline_setup_failed": "No se pudo iniciar el procesamiento: {error}",
    "encoder_lossless": "Máster sin pérdida FFV1 (CPU)",
    "output_quality_label": "Calidad de salida",
    "output_quality_info": "Alta calidad es el valor predeterminado. Los videos sin marca detectada se conservan sin recodificar. El máster sin pérdida guarda los cuadros editados como FFV1/MKV y puede ser extremadamente grande. Ningún perfil amplía.",
    "quality_balanced": "Equilibrada — más pequeña y rápida (con pérdida)",
    "quality_source_faithful": "Alta calidad — recomendada (con pérdida)",
    "quality_lossless_master": "Máster sin pérdida — FFV1/MKV (muy grande)",
    "select_heading": "### 📤 Selecciona videos",
    "select_help": "Usa **Explorar y agregar videos** para abrir el selector múltiple de Windows (Ctrl/Mayús selecciona varios), vuelve a hacer clic para agregar más o arrastra varios videos a la lista.",
    "browse_button": "📁 Explorar y agregar videos",
    "selected_videos_label": "Videos seleccionados",
    "process_button": "🚀 Procesar videos seleccionados",
    "status_label": "Estado del procesamiento",
    "output_folder_label": "Carpeta de salida",
    "completed_outputs_label": "Videos terminados — disponibles de inmediato",
    "instructions": "---\n### 📝 Cómo funciona\n1. Selecciona uno o varios videos MP4, MOV, AVI o MKV\n2. Deja **Eliminar marcas de agua** activado (predeterminado) para quitar una marca de Sora, o desactívalo para usar solo NVIDIA\n3. Para eliminar marcas, elige el motor, la cobertura de máscara y la calidad de salida\n4. Activa por separado la reducción de ruido, el enfoque o la ampliación NVIDIA, o combínalos\n5. Inicia la cola una vez; los videos se procesan uno por uno para mantener estable la GPU\n6. Los resultados aparecen de inmediato con sufijos breves como `*_clean`, `*_dn`, `*_db` y `*_up` (todas las etapas: `*_clean_dn_db_up`) y permanecen en la carpeta indicada\n\n**Sin paso ZIP:** los resultados quedan como archivos de video individuales.",
    "footer": "---\nProyecto SoraWatermarkCleaner original de [linkedlist771](https://github.com/linkedlist771) · FrameMend Portable mantenido y publicado por **Andrei Pemberton** ([@andreipemberton](https://github.com/andreipemberton)) · Colaboradora de programación con IA: **Coda Lilitari** (GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · [Repositorio de FrameMend Portable](https://github.com/CodaLilitari/framemend-portable)\n\nFork comunitario independiente; no está afiliado ni respaldado por linkedlist771, OpenAI o NVIDIA.",
    "phase_detect": "🔍 Detectando marcas de agua",
    "phase_remove": "🧹 Eliminando marcas de agua",
    "phase_audio": "🎵 Conservando audio y metadatos",
    "progress_start": "🚀 Iniciando video {index}/{total}: {name}",
    "progress_complete": "✅ Cola terminada",
    "no_videos": "⚠️ Selecciona uno o más videos primero.",
    "queue_start_failed": "❌ No se pudo iniciar la cola: {error}",
    "queue_ready": "⏳ {total} video(s) en cola. Los archivos terminados aparecerán abajo uno por uno.\n📂 Carpeta de salida: {folder}",
    "item_complete": "✅ Terminado {index}/{total}: {output}\nTerminados {completed}; fallidos {failed}.",
    "item_audio_warning": "⚠️ Terminado {index}/{total}: {output} (el video está limpio, pero falló la unión del audio).\nTerminados {completed}; fallidos {failed}.",
    "item_failed": "❌ Falló {index}/{total}: {name}: {error}\nTerminados {completed}; fallidos {failed}. La cola continuará.",
    "batch_summary": "✅ Se terminaron {completed} de {total} video(s).",
    "batch_failures": "❌ Fallidos {count}: {details}",
    "batch_warnings": "⚠️ Advertencias: {details}",
    "audio_warning_detail": "{name}: falló la unión del audio",
    "single_missing": "⚠️ Selecciona un video primero.",
    "single_success": "✅ Guardado: {output}",
    "single_audio_warning": "⚠️ Se eliminó la marca, pero falló la unión del audio. El resultado limpio solo con video está disponible en {output}.",
    "single_failed": "❌ Error al procesar el video: {error}",
    "noncommercial_accept_label": "Entiendo que E2FGVI-HQ, ProPainter y el prior de ProPainter de DiffuEraser son solo para uso no comercial",
    "noncommercial_accept_info": "Solo se requiere al preparar ProPainter o DiffuEraser. Sus paquetes de modelos verificados se descargan bajo demanda.",
    "noncommercial_accept_error": "Revisa y acepta las condiciones no comerciales del modelo antes de preparar {backend}.",
    "model_setup_progress": "Preparando {backend}: {artifact} ({percent}%)",
    "mask_coverage_label": "Cobertura de máscara",
    "mask_coverage_info": "Controla cómo se estabilizan entre cuadros y se expanden antes del rellenado las cajas de marcas detectadas. Se recomienda Estándar. Amplia captura bordes persistentes, pero reconstruye una mayor parte de la imagen original.",
    "mask_coverage_conservative": "Conservadora — preserva más del original",
    "mask_coverage_standard": "Estándar — recomendada",
    "mask_coverage_wider": "Amplia — mayor cobertura de bordes",
    "watermark_removal_label": "Eliminar marcas de agua",
    "watermark_removal_info": "Activado de forma predeterminada para eliminar marcas de Sora. Desactívalo para ejecutar solo la limpieza NVIDIA, la ampliación o ambas. Los archivos originales nunca se sobrescriben.",
    "processing_action_required": "Activa la eliminación de marcas, la limpieza NVIDIA o la ampliación NVIDIA.",
    "runtime_upscale_only": "**Aceleración:** {device} | Eliminación de marcas: desactivada | Solo procesamiento NVIDIA",
    "runtime_no_processing": "**Aceleración:** {device} | Eliminación de marcas: desactivada | Procesamiento NVIDIA: desactivado — selecciona al menos una acción",
    "postprocess_label": "Posprocesamiento opcional",
    "postprocess_info": "La limpieza NVIDIA opcional se ejecuta en la resolución original; la ampliación opcional le sigue y conserva la relación de aspecto. Con eliminación de marcas y **Conservar máster sin marca** activado, también queda disponible el máster `*_clean` nativo. En el primer uso se descarga el entorno NVIDIA VFX fijado después de aceptar sus condiciones independientes.",
    "postprocess_none": "Ninguno — sin procesamiento NVIDIA",
    "postprocess_nvidia": "Limpieza o ampliación de video NVIDIA (CUDA)",
    "nvidia_cleanup_label": "Limpieza NVIDIA",
    "nvidia_cleanup_info": "Procesamiento opcional a la misma resolución antes de ampliar. Reducir ruido disminuye el ruido de compresión; Quitar desenfoque restaura la claridad de bordes.",
    "nvidia_strength_label": "Intensidad de limpieza",
    "nvidia_strength_info": "Controla el efecto de limpieza seleccionado a la misma resolución. Baja es el valor predeterminado recomendado.",
    "nvidia_upscale_label": "Ampliar con NVIDIA",
    "nvidia_upscale_info": "Amplía opcionalmente el video después de limpiarlo y conserva su relación de aspecto. No se guarda un intermedio de limpieza.",
    "preserve_clean_master_label": "Conservar máster sin marca",
    "preserve_clean_master_info": "Activado de forma predeterminada. Conserva el resultado `*_clean` nativo además del derivado NVIDIA. Si se desactiva, el intermedio limpio generado solo se elimina después de validar el derivado y de que una nueva validación estricta confirme que el archivo `*_clean` generado no cambió. Nunca se elimina un archivo que el usuario haya sustituido o editado. Ante una falla, cancelación o error crítico de configuración de NVIDIA, el respaldo limpio validado se conserva, se muestra y permanece disponible para recuperación.",
    "nvidia_target_label": "Destino de ampliación NVIDIA",
    "nvidia_target_info": "Elige un límite FHD, QHD o UHD que conserve la relación de aspecto, o una escala explícita. NVIDIA VFX admite hasta 4x.",
    "nvidia_target_fhd": "FHD — ajustar dentro de 1920×1080",
    "nvidia_target_qhd": "QHD — ajustar dentro de 2560×1440",
    "nvidia_target_uhd": "UHD — ajustar dentro de 3840×2160 (predeterminado)",
    "nvidia_target_scale_1_5x": "1.5x",
    "nvidia_target_scale_2x": "2x",
    "nvidia_target_scale_3x": "3x",
    "nvidia_target_scale_4x": "4x (máximo)",
    "nvidia_quality_label": "Calidad NVIDIA",
    "nvidia_quality_info": "Standard High es el valor recomendado para video típico. Standard Ultra ofrece la máxima calidad del modo estándar. Clean-source High y Ultra son modos separados para fuentes limpias con alta tasa de bits.",
    "nvidia_quality_standard_high": "Standard High — recomendada",
    "nvidia_quality_standard_ultra": "Standard Ultra — máxima calidad estándar",
    "nvidia_quality_clean_high": "Clean High — recomendada",
    "nvidia_quality_clean_ultra": "Clean Ultra — máximo detalle",
    "nvidia_quality_compressed": "Compressed — reduce artefactos",
    "nvidia_cleanup_off": "Desactivada — sin limpieza",
    "nvidia_cleanup_denoise": "Reducir ruido — disminuye ruido de compresión",
    "nvidia_cleanup_deblur": "Quitar desenfoque — restaura claridad de bordes",
    "nvidia_strength_low": "Baja",
    "nvidia_strength_medium": "Media",
    "nvidia_strength_high": "Alta",
    "nvidia_strength_ultra": "Ultra",
    "nvidia_codec_auto": "Automático — H.264 hasta 4K; HEVC por encima de 4K",
    "nvidia_codec_h264": "H.264 — amplia compatibilidad",
    "nvidia_codec_hevc": "HEVC — resoluciones más altas",
    "nvidia_codec_label": "Códec de salida NVIDIA",
    "nvidia_codec_info": "Automático usa H.264 cuando ambas dimensiones de salida son de hasta 4096 píxeles y HEVC cuando cualquiera supera 4096.",
    "nvidia_terms_accept_label": "Acepto el Acuerdo de licencia de software, las Condiciones de productos de IA y la Licencia de modelos abiertos de NVIDIA para esta descarga opcional",
    "nvidia_terms_accept_info": "Se requiere antes del primer uso. El wheel fijado NVIDIA VFX 0.1.0.1 (descarga aproximada de 468 MiB; instalado, unos 793 MiB) se guarda solo en user_data. No se incluye en ningún ZIP portable. Consulta el [Acuerdo de licencia de software de NVIDIA](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/), las [Condiciones de productos de IA](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/) y la [Licencia de modelos abiertos](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).",
    "nvidia_terms_accept_error": "Acepta las condiciones independientes de NVIDIA antes de instalar o usar la limpieza o ampliación NVIDIA.",
    "runtime_postprocess": " | Posprocesamiento: {postprocess}",
    "postprocess_none_status": "ninguno",
    "postprocess_nvidia_ready": "Procesamiento de video NVIDIA listo",
    "postprocess_nvidia_first_use": "El procesamiento NVIDIA necesita descargar su entorno en el primer uso",
    "postprocess_nvidia_unavailable": "Procesamiento NVIDIA no disponible (requiere Windows x64, CPython 3.13.15 portable y NVIDIA CUDA)",
    "phase_release_cleaner": "Liberando modelos de eliminación de marcas",
    "phase_prepare_upscaler": "Preparando procesamiento de video NVIDIA",
    "phase_upscale": "Procesando con NVIDIA Video Effects",
    "upscale_phase_start": "Iniciando procesamiento NVIDIA para {total} video(s) elegible(s). Ningún archivo de entrada se modifica.",
    "upscale_only_phase_start": "La eliminación de marcas está desactivada. Se inicia el procesamiento NVIDIA para {total} video(s) fuente elegible(s). Los originales no se modifican.",
    "item_upscale_complete": "Procesamiento NVIDIA terminado {index}/{total}: {output}. Se conservó la entrada.",
    "item_upscale_failed": "Falló el procesamiento NVIDIA {index}/{total}: {name}: {error}. Se conservó la entrada.",
    "upscale_setup_failed": "No se pudo iniciar el procesamiento NVIDIA: {error}. Ningún archivo de entrada fue modificado.",
    "batch_upscale_summary": "El procesamiento NVIDIA creó {completed} de {total} derivado(s) elegible(s).",
    "batch_upscale_failures": "Falló el procesamiento NVIDIA en {count}: {details}",
    "upscale_skipped_resolution": "{name}: se omitió en {width}x{height}; el destino elegido no lo ampliaría sin reducirlo; se conservó la entrada",
    "nvidia_upscale_omitted_native": "{name}: el destino solicitado no ampliaría el video de {width}x{height}; se continúa con limpieza a resolución nativa sin ampliación",
    "upscale_skipped_vfr": "{name}: se omitió porque su temporización parece de velocidad de cuadros variable; se conservó la entrada",
    "upscale_skipped_hdr": "{name}: se omitió porque la ruta NVIDIA inicial solo acepta entrada SDR de 8 bits; se conservó la entrada",
    "upscale_skipped_rotation": "{name}: se omitió porque usa metadatos de rotación o matriz de visualización; se conservó la entrada",
    "upscale_skipped_sar": "{name}: se omitió porque usa píxeles no cuadrados ({sar}); se conservó la entrada",
    "upscale_mux_warning": "{name}: el procesamiento NVIDIA terminó con una advertencia de conservación de flujos: {details}",
    "stop_button": "Detener lote actual",
    "stopping_button": "Deteniendo…",
    "cancel_requested": "Se solicitó detener. La operación actual se detendrá en el próximo punto seguro.",
    "batch_cancelled": "El usuario detuvo el lote; se conservaron las salidas terminadas y las entradas.",
    "recovery_heading": "### Recuperar lote interrumpido",
    "recovery_help": "Un lote anterior tiene trabajo sin terminar. La reanudación es manual: se vuelven a validar los archivos terminados y solo se reintentan las etapas pendientes o interrumpidas.",
    "recovery_setting_on": "Activado",
    "recovery_setting_off": "Desactivado",
    "recovery_settings_summary": "**Configuración restaurada (fija para esta reanudación):** {pending}/{total} pendientes; marca={watermark}; motor={cleaner}; salida={output_quality}; máscara={mask}; ruido={denoise}; desenfoque={deblur}; ampliación={upscale}; modelo de ampliación={upscale_quality}; códec={codec}; máster limpio={clean_master}.",
    "recovery_requirements_summary": "**Debes volver a aceptar para esta reanudación:** {requirements}. Estas confirmaciones son explícitas para esta ejecución y no cambian la configuración restaurada.",
    "recovery_requirement_noncommercial": "condiciones de modelos no comerciales",
    "recovery_requirement_nvidia": "condiciones de NVIDIA VFX",
    "recovery_requirement_unresolved": "advertencia de licencias sin resolver",
    "recovery_requirements_none": "ninguno",
    "recovery_details_failed": "No se pudo leer la configuración del lote seleccionado: {error}",
    "recovery_select_label": "Lote recuperable",
    "recovery_choice": "{batch_id} · actualizado {updated_at} · {pending}/{total} pendientes",
    "recovery_resume_button": "Reanudar lote seleccionado",
    "recovery_dismiss_button": "Descartar",
    "recovery_none": "No quedan lotes recuperables.",
    "recovery_resume_ready": "Reanudando {total} videos en {folder}. Se revalidaron los archivos terminados; solo se ejecutará el trabajo pendiente.",
    "recovery_validation_progress": "Validando salidas terminadas: {completed}/{total}",
    "recovery_already_active": "ya hay otra recuperación activa",
    "recovery_more_failures": "+{count} más; consulta batch_state.json",
    "recovery_resume_failed": "No se pudo reanudar el lote: {error}",
    "recovery_source_changed": "{name}: falta el archivo original o cambió; restáuralo antes de reanudar este elemento",
    "recovery_dismissed": "Se descartó el registro de recuperación. No se eliminó ningún archivo existente.",
}

if set(_SPANISH_LATAM) != set(ENGLISH):
    raise RuntimeError(
        "Latin American Spanish translation table does not match English: "
        f"missing={sorted(set(ENGLISH) - set(_SPANISH_LATAM))}, "
        f"extra={sorted(set(_SPANISH_LATAM) - set(ENGLISH))}"
    )
TRANSLATIONS["es-419"] = _SPANISH_LATAM

_KOREAN = {
    "language_label": "언어",
    "header": "# 🎬 FrameMend Portable\n### Windows용 Sora 워터마크 제거기 — 단일 동영상이나 전체 배치에서 워터마크 제거, 노이즈·흐림 개선, 업스케일 또는 단계 조합 실행\n\n워터마크 제거는 기본으로 켜져 있으며 `<원본이름>_clean`을 저장합니다. 독립된 NVIDIA 옵션으로 원본 해상도 정리, 업스케일 또는 둘 다를 워터마크 제거 여부와 관계없이 실행할 수 있습니다. 완료된 결과는 표시된 출력 폴더에 즉시 나타납니다.",
    "runtime": "**가속:** {device} | YOLO {detector_precision} 배치 {detector_batch} | 선택한 백엔드: {backend} | {encoder}",
    "backend_lama_ready": "LaMa FP32 배치 {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQ 사용 불가(CUDA 필요)",
    "backend_propainter_ready": "ProPainter 사용 가능(CUDA, 필요할 때 모델 다운로드)",
    "backend_propainter_unavailable": "ProPainter 사용 불가(CUDA 필요)",
    "backend_diffueraser_ready": "DiffuEraser 사용 가능(실험적, 주문형, 매우 느림)",
    "backend_diffueraser_unavailable": "DiffuEraser 사용 불가(CUDA 필요)",
    "cuda_required_error": "{backend}에는 CUDA 지원 NVIDIA GPU가 필요합니다. 더 느린 CPU 대체 경로를 사용하려면 LaMa를 선택하세요.",
    "cleaning_mode_label": "제거 모드",
    "cleaning_mode_info": "LaMa가 가장 빠르며 느린 CPU 대체 경로도 있습니다. E2FGVI-HQ는 NVIDIA CUDA GPU가 필요하고 인접 프레임을 사용해 깜박임을 줄입니다. ProPainter는 고품질 시간축 옵션입니다. DiffuEraser는 실험적이며 매우 느립니다. 대형 모델은 필요할 때 다운로드됩니다. E2FGVI-HQ, ProPainter 및 DiffuEraser의 ProPainter prior는 비상업적 용도로만 사용할 수 있습니다.",
    "mode_lama": "빠름 — LaMa",
    "mode_e2fgvi": "시간축 고품질 — E2FGVI-HQ(CUDA 필요, 더 느림)",
    "mode_propainter": "고품질 — ProPainter(CUDA, 주문형 모델)",
    "mode_diffueraser": "실험적 — DiffuEraser(CUDA, 주문형, 매우 느림)",
    "nvidia_denoise_enabled_label": "NVIDIA 노이즈 제거",
    "nvidia_denoise_enabled_info": "해상도를 유지하면서 노이즈와 압축 아티팩트를 줄이는 선택 단계입니다. 흐림 제거와 업스케일이 켜져 있으면 그보다 먼저 실행됩니다.",
    "nvidia_denoise_strength_label": "노이즈 제거 강도",
    "nvidia_denoise_strength_info": "낮음이 권장 기본값입니다. 더 강한 설정은 의도한 필름 그레인과 미세 질감을 부드럽게 만들 수 있습니다.",
    "nvidia_deblur_enabled_label": "NVIDIA 흐림 제거",
    "nvidia_deblur_enabled_info": "해상도를 유지하면서 윤곽을 복원하는 선택 단계입니다. 노이즈 제거 뒤, 업스케일 앞에 실행됩니다.",
    "nvidia_deblur_strength_label": "흐림 제거 강도",
    "nvidia_deblur_strength_info": "낮음이 권장 기본값입니다. 압축된 영상에서 강한 설정은 헤일로나 링잉을 만들 수 있습니다.",
    "nvidia_cleanup_chain_warning": "경고 — 고급 정리 체인: 노이즈 제거, 흐림 제거, 선택적 업스케일 순으로 실행합니다. 두 정리 효과를 함께 쓰면 미세 질감이 과도하게 처리될 수 있으므로 각각 낮음부터 시작하세요.",
    "technical_license_warning": "### 기술적 라이선스 경고\n이 구성 요소 감사는 기술 문서이며 법률 자문이 아닙니다. 일부 검출기와 모델 항목은 아직 해결되지 않았습니다. 이 경고에 동의해도 인지 사실만 기록될 뿐, 허가 부여, 라이선스 해결 또는 사용 승인이 되지 않습니다.",
    "unresolved_license_accept_label": "일부 검출기 및 모델 라이선스가 해결되지 않았음을 이해합니다",
    "unresolved_license_accept_info": "해당되는 경우 현재 검출기 가중치와 문서화된 LaMa, PCM, SPyNet 출처 문제를 포함합니다. THIRD_PARTY_COMPONENTS.json과 THIRD_PARTY_NOTICES.md를 확인하세요. 이 확인란은 허가나 법적 승인이 아닙니다.",
    "pipeline_complete": "처리가 완료되었습니다. 출력: {outputs}",
    "pipeline_partial": "일부 성공으로 처리가 끝났습니다. 출력: {outputs}; 실패: {failed}. {details}",
    "pipeline_cancelled": "처리를 중지했습니다. 완료된 출력은 보존했습니다: {outputs}",
    "pipeline_setup_failed": "처리를 시작할 수 없습니다: {error}",
    "encoder_lossless": "FFV1 무손실 마스터(CPU)",
    "output_quality_label": "출력 품질",
    "output_quality_info": "고품질이 기본값입니다. 워터마크가 감지되지 않은 영상은 재인코딩 없이 보존합니다. 무손실 마스터는 편집한 프레임을 FFV1/MKV로 저장하므로 매우 커질 수 있습니다. 어떤 프로필도 업스케일하지 않습니다.",
    "quality_balanced": "균형 — 더 작고 빠름(손실)",
    "quality_source_faithful": "고품질 — 권장(손실)",
    "quality_lossless_master": "무손실 마스터 — FFV1/MKV(매우 큼)",
    "select_heading": "### 📤 동영상 선택",
    "select_help": "**찾아보기 및 동영상 추가**로 Windows 다중 파일 선택기를 엽니다(Ctrl/Shift로 여러 파일 선택). 다시 눌러 더 추가하거나 여러 동영상을 목록으로 끌어오세요.",
    "browse_button": "📁 찾아보기 및 동영상 추가",
    "selected_videos_label": "선택한 동영상",
    "process_button": "🚀 선택한 동영상 처리",
    "status_label": "처리 상태",
    "output_folder_label": "출력 폴더",
    "completed_outputs_label": "완료된 동영상 — 즉시 사용 가능",
    "instructions": "---\n### 📝 사용 방법\n1. MP4, MOV, AVI 또는 MKV 동영상을 하나 이상 선택\n2. Sora 워터마크를 제거하려면 기본으로 켜진 **워터마크 제거**를 유지하고, NVIDIA 처리만 하려면 끄기\n3. 워터마크 제거 시 엔진, 마스크 범위와 출력 품질 선택\n4. NVIDIA 노이즈 제거, 흐림 제거, 업스케일 또는 조합을 각각 켜기\n5. 대기열을 한 번 시작하면 안정적인 GPU 사용을 위해 동영상을 하나씩 처리\n6. 결과는 `*_clean`, `*_dn`, `*_db`, `*_up` 같은 짧은 접미사(모든 단계는 `*_clean_dn_db_up`)로 즉시 나타나며 표시된 출력 폴더에 남습니다\n\n**ZIP 단계 없음:** 결과는 개별 동영상 파일로 유지됩니다.",
    "footer": "---\n원본 SoraWatermarkCleaner 프로젝트: [linkedlist771](https://github.com/linkedlist771) · FrameMend Portable 유지·배포: **Andrei Pemberton** ([@andreipemberton](https://github.com/andreipemberton)) · AI 코딩 협력자: **Coda Lilitari**(GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · [FrameMend Portable 저장소](https://github.com/CodaLilitari/framemend-portable)\n\n독립 커뮤니티 포크이며 linkedlist771, OpenAI 또는 NVIDIA와 제휴하거나 승인을 받지 않았습니다.",
    "phase_detect": "🔍 워터마크 감지 중",
    "phase_remove": "🧹 워터마크 제거 중",
    "phase_audio": "🎵 오디오와 메타데이터 보존 중",
    "progress_start": "🚀 동영상 {index}/{total} 시작: {name}",
    "progress_complete": "✅ 대기열 완료",
    "no_videos": "⚠️ 먼저 동영상을 하나 이상 선택하세요.",
    "queue_start_failed": "❌ 처리 대기열을 시작할 수 없습니다: {error}",
    "queue_ready": "⏳ 동영상 {total}개를 대기열에 추가했습니다. 완료된 파일이 아래에 하나씩 나타납니다.\n📂 출력 폴더: {folder}",
    "item_complete": "✅ 완료 {index}/{total}: {output}\n완료 {completed}, 실패 {failed}.",
    "item_audio_warning": "⚠️ 완료 {index}/{total}: {output}(영상은 정리됐지만 오디오 결합 실패).\n완료 {completed}, 실패 {failed}.",
    "item_failed": "❌ 실패 {index}/{total}: {name}: {error}\n완료 {completed}, 실패 {failed}. 대기열을 계속합니다.",
    "batch_summary": "✅ 동영상 {total}개 중 {completed}개 완료.",
    "batch_failures": "❌ 실패 {count}: {details}",
    "batch_warnings": "⚠️ 경고: {details}",
    "audio_warning_detail": "{name}: 오디오 결합 실패",
    "single_missing": "⚠️ 먼저 동영상을 선택하세요.",
    "single_success": "✅ 저장: {output}",
    "single_audio_warning": "⚠️ 워터마크는 제거됐지만 오디오 결합에 실패했습니다. 정리된 영상 전용 결과는 {output}에 있습니다.",
    "single_failed": "❌ 동영상 처리 오류: {error}",
    "noncommercial_accept_label": "E2FGVI-HQ, ProPainter 및 DiffuEraser의 ProPainter prior가 비상업적 용도로만 제공됨을 이해합니다",
    "noncommercial_accept_info": "ProPainter 또는 DiffuEraser 준비 시에만 필요합니다. 검증된 모델 팩은 필요할 때 다운로드됩니다.",
    "noncommercial_accept_error": "{backend}를 준비하기 전에 비상업적 모델 조건을 검토하고 동의하세요.",
    "model_setup_progress": "{backend} 준비 중: {artifact} ({percent}%)",
    "mask_coverage_label": "마스크 범위",
    "mask_coverage_info": "감지된 워터마크 상자를 프레임 간 안정화하고 인페인팅 전에 확장하는 정도를 조절합니다. 표준을 권장합니다. 넓게는 남는 가장자리를 잘 잡지만 원본 영상을 더 많이 재구성합니다.",
    "mask_coverage_conservative": "보수적 — 원본을 더 많이 보존",
    "mask_coverage_standard": "표준 — 권장",
    "mask_coverage_wider": "넓게 — 가장자리 범위 강화",
    "watermark_removal_label": "워터마크 제거",
    "watermark_removal_info": "Sora 워터마크 제거를 위해 기본으로 켜져 있습니다. 선택적 NVIDIA 정리, 업스케일 또는 둘 다만 실행하려면 끄세요. 원본 파일은 절대 덮어쓰지 않습니다.",
    "processing_action_required": "워터마크 제거, NVIDIA 정리 또는 NVIDIA 업스케일을 켜세요.",
    "runtime_upscale_only": "**가속:** {device} | 워터마크 제거: 끔 | NVIDIA 전용 처리",
    "runtime_no_processing": "**가속:** {device} | 워터마크 제거: 끔 | NVIDIA 처리: 끔 — 하나 이상의 작업을 선택하세요",
    "postprocess_label": "선택적 후처리",
    "postprocess_info": "선택적 NVIDIA 정리는 원본 해상도에서 실행되고, 선택적 업스케일이 화면비를 유지하며 이어집니다. 워터마크 제거와 **워터마크 제거 마스터 보존**을 켜면 원본 해상도 `*_clean` 마스터도 사용할 수 있습니다. 처음 사용할 때 NVIDIA 별도 조건에 동의하면 고정된 NVIDIA VFX 런타임을 다운로드합니다.",
    "postprocess_none": "없음 — NVIDIA 처리 안 함",
    "postprocess_nvidia": "NVIDIA 동영상 정리/업스케일(CUDA)",
    "nvidia_cleanup_label": "NVIDIA 정리",
    "nvidia_cleanup_info": "업스케일 전 같은 해상도에서 실행하는 선택 처리입니다. 노이즈 제거는 압축 노이즈를 줄이고 흐림 제거는 윤곽 선명도를 복원합니다.",
    "nvidia_strength_label": "정리 강도",
    "nvidia_strength_info": "선택한 동일 해상도 정리 효과를 조절합니다. 낮음이 권장 기본값입니다.",
    "nvidia_upscale_label": "NVIDIA 업스케일",
    "nvidia_upscale_info": "정리 후 화면비를 유지하며 동영상을 선택적으로 확대합니다. 정리 중간 파일은 저장하지 않습니다.",
    "preserve_clean_master_label": "워터마크 제거 마스터 보존",
    "preserve_clean_master_info": "기본으로 켜져 있습니다. NVIDIA 파생 결과와 함께 원본 해상도 `*_clean` 결과도 보존합니다. 끄면 파생 결과 검증이 성공하고 새 정밀 검증에서 생성된 `*_clean` 파일이 변경되지 않았음을 확인한 뒤에만 생성된 정리 중간 파일을 삭제합니다. 사용자가 교체하거나 편집한 파일은 절대 삭제하지 않습니다. 처리 실패, 취소 또는 치명적인 NVIDIA 설정 오류가 발생하면 검증된 정리 대체 파일을 표시하고 복구 가능한 상태로 보존합니다.",
    "nvidia_target_label": "NVIDIA 업스케일 목표",
    "nvidia_target_info": "화면비를 유지하는 FHD, QHD, UHD 범위 또는 명시적 배율을 선택합니다. NVIDIA VFX는 최대 4배를 지원합니다.",
    "nvidia_target_fhd": "FHD — 1920×1080 이내",
    "nvidia_target_qhd": "QHD — 2560×1440 이내",
    "nvidia_target_uhd": "UHD — 3840×2160 이내(기본)",
    "nvidia_target_scale_1_5x": "1.5배",
    "nvidia_target_scale_2x": "2배",
    "nvidia_target_scale_3x": "3배",
    "nvidia_target_scale_4x": "4배(최대)",
    "nvidia_quality_label": "NVIDIA 품질",
    "nvidia_quality_info": "일반적인 원본 영상에는 Standard High가 권장 기본값입니다. Standard Ultra는 표준 모드의 최고 품질입니다. Clean-source High와 Ultra는 이미 깨끗한 고비트레이트 원본용 별도 모드입니다.",
    "nvidia_quality_standard_high": "Standard High — 권장",
    "nvidia_quality_standard_ultra": "Standard Ultra — 최고 표준 품질",
    "nvidia_quality_clean_high": "Clean High — 권장",
    "nvidia_quality_clean_ultra": "Clean Ultra — 최대 디테일",
    "nvidia_quality_compressed": "Compressed — 아티팩트 억제",
    "nvidia_cleanup_off": "끔 — 정리 안 함",
    "nvidia_cleanup_denoise": "노이즈 제거 — 압축 노이즈 감소",
    "nvidia_cleanup_deblur": "흐림 제거 — 윤곽 선명도 복원",
    "nvidia_strength_low": "낮음",
    "nvidia_strength_medium": "중간",
    "nvidia_strength_high": "높음",
    "nvidia_strength_ultra": "최고",
    "nvidia_codec_auto": "자동 — 4K까지 H.264, 4K 초과는 HEVC",
    "nvidia_codec_h264": "H.264 — 폭넓은 호환성",
    "nvidia_codec_hevc": "HEVC — 더 높은 해상도",
    "nvidia_codec_label": "NVIDIA 출력 코덱",
    "nvidia_codec_info": "자동은 출력의 두 치수가 모두 4096픽셀 이하면 H.264, 하나라도 4096을 초과하면 HEVC를 사용합니다.",
    "nvidia_terms_accept_label": "이 선택적 다운로드에 대한 NVIDIA Software License Agreement, AI Product Terms 및 Open Model License에 동의합니다",
    "nvidia_terms_accept_info": "처음 사용하기 전에 필요합니다. 고정 NVIDIA VFX 0.1.0.1 wheel(약 468 MiB 다운로드, 약 793 MiB 설치)은 user_data 아래에만 저장되며 portable ZIP에는 포함되지 않습니다. [NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/), [AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/), [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)를 확인하세요.",
    "nvidia_terms_accept_error": "NVIDIA 정리 또는 업스케일을 설치하거나 사용하기 전에 NVIDIA 별도 조건에 동의하세요.",
    "runtime_postprocess": " | 후처리: {postprocess}",
    "postprocess_none_status": "없음",
    "postprocess_nvidia_ready": "NVIDIA 동영상 처리 준비 완료",
    "postprocess_nvidia_first_use": "NVIDIA 동영상 처리에 최초 런타임 다운로드가 필요합니다",
    "postprocess_nvidia_unavailable": "NVIDIA 동영상 처리 사용 불가(Windows x64, portable CPython 3.13.15, NVIDIA CUDA 필요)",
    "phase_release_cleaner": "워터마크 제거 모델 해제 중",
    "phase_prepare_upscaler": "NVIDIA 동영상 처리 준비 중",
    "phase_upscale": "NVIDIA Video Effects로 처리 중",
    "upscale_phase_start": "대상 동영상 {total}개의 NVIDIA 처리를 시작합니다. 모든 입력 파일은 변경되지 않습니다.",
    "upscale_only_phase_start": "워터마크 제거가 꺼져 있습니다. 대상 원본 동영상 {total}개의 NVIDIA 처리를 시작합니다. 원본은 변경되지 않습니다.",
    "item_upscale_complete": "NVIDIA 처리 완료 {index}/{total}: {output}. 입력 파일을 보존했습니다.",
    "item_upscale_failed": "NVIDIA 처리 실패 {index}/{total}: {name}: {error}. 입력 파일을 보존했습니다.",
    "upscale_setup_failed": "NVIDIA 동영상 처리를 시작할 수 없습니다: {error}. 모든 입력 파일은 변경되지 않았습니다.",
    "batch_upscale_summary": "NVIDIA 처리로 대상 {total}개 중 {completed}개의 파생 결과를 만들었습니다.",
    "batch_upscale_failures": "NVIDIA 처리 실패 {count}: {details}",
    "upscale_skipped_resolution": "{name}: {width}x{height}에서는 선택한 목표가 축소 없이 확대하지 않으므로 건너뛰었습니다. 입력 파일을 보존했습니다",
    "nvidia_upscale_omitted_native": "{name}: 요청한 목표가 {width}x{height} 동영상을 확대하지 않으므로 업스케일 없이 원본 해상도 정리를 계속합니다",
    "upscale_skipped_vfr": "{name}: 타이밍이 가변 프레임률로 보이므로 건너뛰었습니다. 입력 파일을 보존했습니다",
    "upscale_skipped_hdr": "{name}: 초기 NVIDIA 경로가 SDR 8비트 입력만 지원하므로 건너뛰었습니다. 입력 파일을 보존했습니다",
    "upscale_skipped_rotation": "{name}: 회전/표시 행렬 메타데이터를 사용하므로 건너뛰었습니다. 입력 파일을 보존했습니다",
    "upscale_skipped_sar": "{name}: 비정사각형 픽셀({sar})을 사용하므로 건너뛰었습니다. 입력 파일을 보존했습니다",
    "upscale_mux_warning": "{name}: NVIDIA 처리가 완료됐지만 스트림 보존 경고가 있습니다: {details}",
    "stop_button": "현재 배치 중지",
    "stopping_button": "중지 중…",
    "cancel_requested": "중지를 요청했습니다. 현재 작업은 다음 안전 지점에서 멈춥니다.",
    "batch_cancelled": "사용자가 배치를 중지했습니다. 완료된 출력과 입력 파일을 보존했습니다.",
    "recovery_heading": "### 중단된 배치 복구",
    "recovery_help": "이전 배치에 미완료 작업이 있습니다. 재개는 수동입니다. 완료 파일을 다시 검증하고 보류 또는 중단된 단계만 재시도합니다.",
    "recovery_setting_on": "켜짐",
    "recovery_setting_off": "꺼짐",
    "recovery_settings_summary": "**복원한 설정(이번 재개에서 고정):** {pending}/{total}개 보류; 워터마크={watermark}; 제거기={cleaner}; 출력={output_quality}; 마스크={mask}; 노이즈 제거={denoise}; 흐림 제거={deblur}; 업스케일={upscale}; 업스케일 모델={upscale_quality}; 코덱={codec}; 클린 마스터={clean_master}.",
    "recovery_requirements_summary": "**이번 재개에 다시 동의 필요:** {requirements}. 이 확인은 이번 실행에 명시적으로 적용되며 복원한 처리 설정을 바꾸지 않습니다.",
    "recovery_requirement_noncommercial": "비상업적 모델 조건",
    "recovery_requirement_nvidia": "NVIDIA VFX 조건",
    "recovery_requirement_unresolved": "미해결 라이선스 경고",
    "recovery_requirements_none": "없음",
    "recovery_details_failed": "선택한 배치 설정을 읽을 수 없습니다: {error}",
    "recovery_select_label": "복구 가능한 배치",
    "recovery_choice": "{batch_id} · {updated_at} 업데이트 · {pending}/{total} 보류",
    "recovery_resume_button": "선택한 배치 재개",
    "recovery_dismiss_button": "무시",
    "recovery_none": "복구 가능한 배치가 없습니다.",
    "recovery_resume_ready": "{folder}의 동영상 {total}개를 재개합니다. 완료 파일을 재검증했으며 미완료 작업만 실행합니다.",
    "recovery_validation_progress": "완료 출력 검증 중: {completed}/{total}",
    "recovery_already_active": "다른 복구 실행이 이미 활성 상태입니다",
    "recovery_more_failures": "{count}개 더 있음. batch_state.json을 확인하세요",
    "recovery_resume_failed": "배치를 재개할 수 없습니다: {error}",
    "recovery_source_changed": "{name}: 원본 파일이 없거나 변경됐습니다. 이 항목을 재개하기 전에 원본을 복원하세요",
    "recovery_dismissed": "복구 기록을 무시했습니다. 기존 파일은 삭제하지 않았습니다.",
}

if set(_KOREAN) != set(ENGLISH):
    raise RuntimeError(
        "Korean translation table does not match English: "
        f"missing={sorted(set(ENGLISH) - set(_KOREAN))}, "
        f"extra={sorted(set(_KOREAN) - set(ENGLISH))}"
    )
TRANSLATIONS["ko-KR"] = _KOREAN

_FRENCH = {
    "language_label": "Langue",
    "header": "# 🎬 FrameMend Portable\n### Suppresseur de filigrane Sora pour Windows — supprimez les filigranes, réduisez le bruit ou le flou, agrandissez, ou combinez ces étapes pour une vidéo ou un lot entier\n\nLa suppression du filigrane est activée par défaut et enregistre `<nom-original>_clean`. Des réglages NVIDIA indépendants permettent de nettoyer à la résolution source, d’agrandir, ou de faire les deux, avec ou sans suppression du filigrane. Chaque résultat terminé apparaît immédiatement dans le dossier de sortie indiqué.",
    "runtime": "**Accélération :** {device} | YOLO {detector_precision}, lot {detector_batch} | Moteur sélectionné : {backend} | {encoder}",
    "backend_lama_ready": "LaMa FP32, lot {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQ indisponible (CUDA requis)",
    "backend_propainter_ready": "ProPainter disponible (CUDA ; modèle téléchargé à la demande)",
    "backend_propainter_unavailable": "ProPainter indisponible (CUDA requis)",
    "backend_diffueraser_ready": "DiffuEraser disponible (expérimental, à la demande, très lent)",
    "backend_diffueraser_unavailable": "DiffuEraser indisponible (CUDA requis)",
    "cuda_required_error": "{backend} nécessite un GPU NVIDIA avec CUDA. Sélectionnez LaMa pour utiliser le repli CPU plus lent.",
    "cleaning_mode_label": "Mode de suppression",
    "cleaning_mode_info": "LaMa est le plus rapide et propose un repli CPU plus lent. E2FGVI-HQ nécessite un GPU NVIDIA CUDA et utilise les images voisines pour réduire le scintillement. ProPainter est l’option temporelle de haute qualité. DiffuEraser est expérimental et très lent. Leurs grands modèles sont téléchargés à la demande. E2FGVI-HQ, ProPainter et le prior ProPainter de DiffuEraser sont réservés à un usage non commercial.",
    "mode_lama": "Rapide — LaMa",
    "mode_e2fgvi": "Qualité temporelle — E2FGVI-HQ (CUDA requis, plus lent)",
    "mode_propainter": "Haute qualité — ProPainter (CUDA ; modèle à la demande)",
    "mode_diffueraser": "Expérimental — DiffuEraser (CUDA ; à la demande ; très lent)",
    "nvidia_denoise_enabled_label": "Débruiter avec NVIDIA",
    "nvidia_denoise_enabled_info": "Réduction facultative du bruit et des artefacts de compression à résolution identique. Elle précède le défloutage et l’agrandissement lorsque ces étapes sont activées.",
    "nvidia_denoise_strength_label": "Intensité du débruitage",
    "nvidia_denoise_strength_info": "Faible est la valeur recommandée. Des réglages plus forts peuvent adoucir le grain volontaire et les textures fines.",
    "nvidia_deblur_enabled_label": "Déflouter avec NVIDIA",
    "nvidia_deblur_enabled_info": "Restauration facultative des contours à résolution identique. Elle suit le débruitage et précède l’agrandissement lorsque ces étapes sont activées.",
    "nvidia_deblur_strength_label": "Intensité du défloutage",
    "nvidia_deblur_strength_info": "Faible est la valeur recommandée. Des réglages plus forts peuvent créer des halos ou des oscillations sur les sources compressées.",
    "nvidia_cleanup_chain_warning": "Avertissement — chaîne de nettoyage avancée : Débruitage, puis Défloutage, puis agrandissement facultatif. Cumuler les deux nettoyages peut surtraiter les textures fines ; commencez par Faible pour chacun.",
    "technical_license_warning": "### Avertissement technique sur les licences\nCet audit des composants est une documentation technique, pas un conseil juridique. Certaines entrées de détecteurs et de modèles restent non résolues. Accepter cet avertissement signale seulement que vous en avez pris connaissance ; cela n’accorde aucune autorisation, ne résout aucune licence et n’autorise aucun usage.",
    "unresolved_license_accept_label": "Je comprends que certaines licences de détecteurs et de modèles restent non résolues",
    "unresolved_license_accept_info": "Cela inclut les poids actuels du détecteur et, selon le cas, les questions documentées de provenance de LaMa, PCM et SPyNet. Consultez THIRD_PARTY_COMPONENTS.json et THIRD_PARTY_NOTICES.md. Cocher cette case ne constitue ni une autorisation ni une validation juridique.",
    "pipeline_complete": "Traitement terminé. Sorties : {outputs}",
    "pipeline_partial": "Traitement terminé avec un succès partiel. Sorties : {outputs} ; échecs : {failed}. {details}",
    "pipeline_cancelled": "Traitement arrêté. Les sorties terminées ont été conservées : {outputs}",
    "pipeline_setup_failed": "Impossible de démarrer le traitement : {error}",
    "encoder_lossless": "Master sans perte FFV1 (CPU)",
    "output_quality_label": "Qualité de sortie",
    "output_quality_info": "Haute qualité est la valeur par défaut. Les vidéos sans filigrane détecté sont conservées sans réencodage. Le master sans perte stocke les images modifiées en FFV1/MKV et peut être extrêmement volumineux. Aucun profil n’agrandit.",
    "quality_balanced": "Équilibrée — plus petite et plus rapide (avec perte)",
    "quality_source_faithful": "Haute qualité — recommandée (avec perte)",
    "quality_lossless_master": "Master sans perte — FFV1/MKV (très volumineux)",
    "select_heading": "### 📤 Sélectionner des vidéos",
    "select_help": "Utilisez **Parcourir et ajouter des vidéos** pour ouvrir le sélecteur multiple de Windows (Ctrl/Maj sélectionne plusieurs fichiers), cliquez de nouveau pour en ajouter, ou faites glisser plusieurs vidéos dans la liste.",
    "browse_button": "📁 Parcourir et ajouter des vidéos",
    "selected_videos_label": "Vidéos sélectionnées",
    "process_button": "🚀 Traiter les vidéos sélectionnées",
    "status_label": "État du traitement",
    "output_folder_label": "Dossier de sortie",
    "completed_outputs_label": "Vidéos terminées — disponibles immédiatement",
    "instructions": "---\n### 📝 Fonctionnement\n1. Sélectionnez une ou plusieurs vidéos MP4, MOV, AVI ou MKV\n2. Laissez **Supprimer les filigranes** activé (par défaut) pour retirer un filigrane Sora, ou désactivez-le pour un traitement NVIDIA seul\n3. Pour la suppression, choisissez le moteur, la couverture du masque et la qualité de sortie\n4. Activez séparément le débruitage, le défloutage ou l’agrandissement NVIDIA, ou combinez-les\n5. Démarrez la file une fois ; les vidéos sont traitées une par une pour stabiliser l’usage du GPU\n6. Les résultats apparaissent immédiatement avec des suffixes courts tels que `*_clean`, `*_dn`, `*_db` et `*_up` (toutes les étapes : `*_clean_dn_db_up`), puis restent dans le dossier indiqué\n\n**Aucune étape ZIP :** les résultats restent des fichiers vidéo individuels.",
    "footer": "---\nProjet SoraWatermarkCleaner original par [linkedlist771](https://github.com/linkedlist771) · FrameMend Portable maintenu et publié par **Andrei Pemberton** ([@andreipemberton](https://github.com/andreipemberton)) · Collaboratrice de programmation IA : **Coda Lilitari** (GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · [Dépôt FrameMend Portable](https://github.com/CodaLilitari/framemend-portable)\n\nFork communautaire indépendant ; ni affilié ni approuvé par linkedlist771, OpenAI ou NVIDIA.",
    "phase_detect": "🔍 Détection des filigranes",
    "phase_remove": "🧹 Suppression des filigranes",
    "phase_audio": "🎵 Conservation de l’audio et des métadonnées",
    "progress_start": "🚀 Démarrage de la vidéo {index}/{total} : {name}",
    "progress_complete": "✅ File terminée",
    "no_videos": "⚠️ Sélectionnez d’abord une ou plusieurs vidéos.",
    "queue_start_failed": "❌ Impossible de démarrer la file : {error}",
    "queue_ready": "⏳ {total} vidéo(s) en attente. Les fichiers terminés apparaîtront ci-dessous un par un.\n📂 Dossier de sortie : {folder}",
    "item_complete": "✅ Terminé {index}/{total} : {output}\nTerminés : {completed} ; échecs : {failed}.",
    "item_audio_warning": "⚠️ Terminé {index}/{total} : {output} (vidéo nettoyée, mais fusion audio en échec).\nTerminés : {completed} ; échecs : {failed}.",
    "item_failed": "❌ Échec {index}/{total} : {name} : {error}\nTerminés : {completed} ; échecs : {failed}. Poursuite de la file.",
    "batch_summary": "✅ {completed} vidéo(s) terminée(s) sur {total}.",
    "batch_failures": "❌ Échecs {count} : {details}",
    "batch_warnings": "⚠️ Avertissements : {details}",
    "audio_warning_detail": "{name} : échec de la fusion audio",
    "single_missing": "⚠️ Sélectionnez d’abord une vidéo.",
    "single_success": "✅ Enregistré : {output}",
    "single_audio_warning": "⚠️ Le filigrane a été supprimé, mais la fusion audio a échoué. Le résultat vidéo nettoyé sans audio est disponible ici : {output}.",
    "single_failed": "❌ Erreur de traitement vidéo : {error}",
    "noncommercial_accept_label": "Je comprends que E2FGVI-HQ, ProPainter et le prior ProPainter de DiffuEraser sont réservés à un usage non commercial",
    "noncommercial_accept_info": "Requis uniquement lors de la préparation de ProPainter ou DiffuEraser. Leurs packs de modèles vérifiés sont téléchargés à la demande.",
    "noncommercial_accept_error": "Examinez et acceptez les conditions non commerciales des modèles avant de préparer {backend}.",
    "model_setup_progress": "Préparation de {backend} : {artifact} ({percent} %)",
    "mask_coverage_label": "Couverture du masque",
    "mask_coverage_info": "Contrôle la stabilisation entre les images et l’extension avant remplissage des zones de filigrane détectées. Standard est recommandé. Large saisit mieux les bords persistants, mais reconstruit une plus grande partie de l’image source.",
    "mask_coverage_conservative": "Prudente — préserve davantage la source",
    "mask_coverage_standard": "Standard — recommandée",
    "mask_coverage_wider": "Large — couverture renforcée des bords",
    "watermark_removal_label": "Supprimer les filigranes",
    "watermark_removal_info": "Activé par défaut pour supprimer les filigranes Sora. Désactivez-le pour exécuter uniquement le nettoyage NVIDIA, l’agrandissement ou les deux. Les fichiers sources ne sont jamais écrasés.",
    "processing_action_required": "Activez la suppression du filigrane, le nettoyage NVIDIA ou l’agrandissement NVIDIA.",
    "runtime_upscale_only": "**Accélération :** {device} | Suppression du filigrane : désactivée | Traitement NVIDIA seul",
    "runtime_no_processing": "**Accélération :** {device} | Suppression du filigrane : désactivée | Traitement NVIDIA : désactivé — sélectionnez au moins une action",
    "postprocess_label": "Post-traitement facultatif",
    "postprocess_info": "Le nettoyage NVIDIA facultatif s’effectue à la résolution source ; l’agrandissement facultatif suit en conservant le format. Si la suppression et **Conserver le master sans filigrane** sont activées, le master natif `*_clean` reste aussi disponible. Au premier usage, le moteur NVIDIA VFX épinglé est téléchargé après acceptation de ses conditions distinctes.",
    "postprocess_none": "Aucun — aucun traitement NVIDIA",
    "postprocess_nvidia": "Nettoyage et/ou agrandissement vidéo NVIDIA (CUDA)",
    "nvidia_cleanup_label": "Nettoyage NVIDIA",
    "nvidia_cleanup_info": "Traitement facultatif à résolution identique avant l’agrandissement. Débruiter réduit le bruit de compression ; Déflouter restaure la netteté des contours.",
    "nvidia_strength_label": "Intensité du nettoyage",
    "nvidia_strength_info": "Règle l’effet de nettoyage sélectionné à résolution identique. Faible est la valeur recommandée.",
    "nvidia_upscale_label": "Agrandir avec NVIDIA",
    "nvidia_upscale_info": "Agrandit facultativement la vidéo après le nettoyage en conservant son format. Aucun intermédiaire de nettoyage n’est enregistré.",
    "preserve_clean_master_label": "Conserver le master sans filigrane",
    "preserve_clean_master_info": "Activé par défaut. Conserve le résultat natif `*_clean` en plus du dérivé NVIDIA. Si cette option est désactivée, l’intermédiaire nettoyé généré n’est supprimé qu’après validation du dérivé et après qu’une nouvelle validation stricte a confirmé que le fichier `*_clean` généré est inchangé. Un fichier remplacé ou modifié par l’utilisateur n’est jamais supprimé. En cas d’échec, d’annulation ou d’erreur fatale de configuration NVIDIA, le fichier nettoyé de secours validé reste visible et récupérable.",
    "nvidia_target_label": "Cible d’agrandissement NVIDIA",
    "nvidia_target_info": "Choisissez une enveloppe FHD, QHD ou UHD respectant le format, ou un facteur explicite. NVIDIA VFX prend en charge jusqu’à 4x.",
    "nvidia_target_fhd": "FHD — tenir dans 1920×1080",
    "nvidia_target_qhd": "QHD — tenir dans 2560×1440",
    "nvidia_target_uhd": "UHD — tenir dans 3840×2160 (par défaut)",
    "nvidia_target_scale_1_5x": "1,5x",
    "nvidia_target_scale_2x": "2x",
    "nvidia_target_scale_3x": "3x",
    "nvidia_target_scale_4x": "4x (maximum)",
    "nvidia_quality_label": "Qualité NVIDIA",
    "nvidia_quality_info": "Standard High est le choix recommandé pour une source vidéo ordinaire. Standard Ultra offre la qualité maximale du mode standard. Clean-source High et Ultra sont des modes distincts pour les sources déjà propres à haut débit.",
    "nvidia_quality_standard_high": "Standard High — recommandée",
    "nvidia_quality_standard_ultra": "Standard Ultra — qualité standard maximale",
    "nvidia_quality_clean_high": "Clean High — recommandée",
    "nvidia_quality_clean_ultra": "Clean Ultra — détails maximaux",
    "nvidia_quality_compressed": "Compressed — réduit les artefacts",
    "nvidia_cleanup_off": "Désactivé — aucun nettoyage",
    "nvidia_cleanup_denoise": "Débruiter — réduit le bruit de compression",
    "nvidia_cleanup_deblur": "Déflouter — restaure la netteté des contours",
    "nvidia_strength_low": "Faible",
    "nvidia_strength_medium": "Moyenne",
    "nvidia_strength_high": "Élevée",
    "nvidia_strength_ultra": "Ultra",
    "nvidia_codec_auto": "Auto — H.264 jusqu’à 4K ; HEVC au-delà de 4K",
    "nvidia_codec_h264": "H.264 — compatibilité étendue",
    "nvidia_codec_hevc": "HEVC — résolutions plus élevées",
    "nvidia_codec_label": "Codec de sortie NVIDIA",
    "nvidia_codec_info": "Auto utilise H.264 lorsque les deux dimensions de sortie ne dépassent pas 4096 pixels, et HEVC dès que l’une dépasse 4096.",
    "nvidia_terms_accept_label": "J’accepte l’Accord de licence logicielle, les Conditions des produits d’IA et la Licence de modèle ouvert NVIDIA pour ce téléchargement facultatif",
    "nvidia_terms_accept_info": "Requis avant le premier usage. Le wheel NVIDIA VFX 0.1.0.1 épinglé (environ 468 Mio téléchargés ; 793 Mio installés) est stocké uniquement sous user_data et n’est inclus dans aucun ZIP portable. Consultez l’[Accord de licence logicielle NVIDIA](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/), les [Conditions des produits d’IA](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/) et la [Licence de modèle ouvert](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).",
    "nvidia_terms_accept_error": "Acceptez les conditions distinctes de NVIDIA avant d’installer ou d’utiliser le nettoyage ou l’agrandissement NVIDIA.",
    "runtime_postprocess": " | Post-traitement : {postprocess}",
    "postprocess_none_status": "aucun",
    "postprocess_nvidia_ready": "Traitement vidéo NVIDIA prêt",
    "postprocess_nvidia_first_use": "Le traitement vidéo NVIDIA nécessite le téléchargement initial de son moteur",
    "postprocess_nvidia_unavailable": "Traitement vidéo NVIDIA indisponible (Windows x64, CPython 3.13.15 portable et NVIDIA CUDA requis)",
    "phase_release_cleaner": "Libération des modèles de suppression du filigrane",
    "phase_prepare_upscaler": "Préparation du traitement vidéo NVIDIA",
    "phase_upscale": "Traitement avec NVIDIA Video Effects",
    "upscale_phase_start": "Démarrage du traitement NVIDIA pour {total} vidéo(s) admissible(s). Chaque fichier d’entrée reste inchangé.",
    "upscale_only_phase_start": "La suppression du filigrane est désactivée. Démarrage du traitement NVIDIA pour {total} vidéo(s) source admissible(s). Les originaux restent inchangés.",
    "item_upscale_complete": "Traitement NVIDIA terminé {index}/{total} : {output}. Fichier d’entrée conservé.",
    "item_upscale_failed": "Échec du traitement NVIDIA {index}/{total} : {name} : {error}. Fichier d’entrée conservé.",
    "upscale_setup_failed": "Impossible de démarrer le traitement vidéo NVIDIA : {error}. Tous les fichiers d’entrée restent inchangés.",
    "batch_upscale_summary": "Le traitement NVIDIA a créé {completed} dérivé(s) admissible(s) sur {total}.",
    "batch_upscale_failures": "Échecs du traitement NVIDIA {count} : {details}",
    "upscale_skipped_resolution": "{name} : ignoré à {width}x{height} ; la cible choisie ne l’agrandirait pas sans réduction ; l’entrée a été conservée",
    "nvidia_upscale_omitted_native": "{name} : la cible demandée n’agrandirait pas la vidéo {width}x{height} ; poursuite du nettoyage à la résolution native sans agrandissement",
    "upscale_skipped_vfr": "{name} : ignoré car sa cadence semble variable ; l’entrée a été conservée",
    "upscale_skipped_hdr": "{name} : ignoré car le chemin NVIDIA initial n’accepte que les entrées SDR 8 bits ; l’entrée a été conservée",
    "upscale_skipped_rotation": "{name} : ignoré car il utilise des métadonnées de rotation ou de matrice d’affichage ; l’entrée a été conservée",
    "upscale_skipped_sar": "{name} : ignoré car il utilise des pixels non carrés ({sar}) ; l’entrée a été conservée",
    "upscale_mux_warning": "{name} : traitement NVIDIA terminé avec un avertissement de conservation des flux : {details}",
    "stop_button": "Arrêter le lot actuel",
    "stopping_button": "Arrêt…",
    "cancel_requested": "Arrêt demandé. L’opération actuelle s’arrêtera au prochain point sûr.",
    "batch_cancelled": "Lot arrêté par l’utilisateur ; les sorties terminées et les fichiers d’entrée ont été conservés.",
    "recovery_heading": "### Récupérer un lot interrompu",
    "recovery_help": "Un lot précédent contient du travail inachevé. La reprise est manuelle : les fichiers terminés sont revalidés et seules les étapes en attente ou interrompues sont relancées.",
    "recovery_setting_on": "Activé",
    "recovery_setting_off": "Désactivé",
    "recovery_settings_summary": "**Réglages restaurés (figés pour cette reprise) :** {pending}/{total} en attente ; filigrane={watermark} ; moteur={cleaner} ; sortie={output_quality} ; masque={mask} ; débruitage={denoise} ; défloutage={deblur} ; agrandissement={upscale} ; modèle d’agrandissement={upscale_quality} ; codec={codec} ; master nettoyé={clean_master}.",
    "recovery_requirements_summary": "**Nouvelle acceptation requise pour cette reprise :** {requirements}. Ces confirmations sont explicites pour cette exécution et ne changent pas les réglages restaurés.",
    "recovery_requirement_noncommercial": "conditions des modèles non commerciaux",
    "recovery_requirement_nvidia": "conditions NVIDIA VFX",
    "recovery_requirement_unresolved": "avertissement de licences non résolues",
    "recovery_requirements_none": "aucune",
    "recovery_details_failed": "Impossible de lire les réglages du lot sélectionné : {error}",
    "recovery_select_label": "Lot récupérable",
    "recovery_choice": "{batch_id} · mis à jour {updated_at} · {pending}/{total} en attente",
    "recovery_resume_button": "Reprendre le lot sélectionné",
    "recovery_dismiss_button": "Ignorer",
    "recovery_none": "Aucun lot récupérable restant.",
    "recovery_resume_ready": "Reprise de {total} vidéos dans {folder}. Les fichiers terminés ont été revalidés ; seul le travail inachevé sera exécuté.",
    "recovery_validation_progress": "Validation des sorties terminées : {completed}/{total}",
    "recovery_already_active": "une autre récupération est déjà active",
    "recovery_more_failures": "+{count} autres ; consultez batch_state.json",
    "recovery_resume_failed": "Impossible de reprendre le lot : {error}",
    "recovery_source_changed": "{name} : le fichier source manque ou a changé ; restaurez l’original avant de reprendre cet élément",
    "recovery_dismissed": "Enregistrement de récupération ignoré. Aucun fichier existant n’a été supprimé.",
}

if set(_FRENCH) != set(ENGLISH):
    raise RuntimeError(
        "French translation table does not match English: "
        f"missing={sorted(set(ENGLISH) - set(_FRENCH))}, "
        f"extra={sorted(set(_FRENCH) - set(ENGLISH))}"
    )
TRANSLATIONS["fr-FR"] = _FRENCH

_BRAZILIAN_PORTUGUESE = {
    "language_label": "Idioma",
    "header": "# 🎬 FrameMend Portable\n### Removedor de marca-d’água do Sora para Windows — remova marcas, reduza ruído ou desfoque, amplie ou combine as etapas em um vídeo ou lote inteiro\n\nA remoção de marca-d’água vem ativada e salva `<nome-original>_clean`. Controles NVIDIA independentes permitem limpar na resolução original, ampliar ou fazer ambos, com ou sem remoção da marca. Cada resultado concluído aparece imediatamente na pasta de saída indicada.",
    "runtime": "**Aceleração:** {device} | YOLO {detector_precision}, lote {detector_batch} | Mecanismo selecionado: {backend} | {encoder}",
    "backend_lama_ready": "LaMa FP32, lote {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQ indisponível (requer CUDA)",
    "backend_propainter_ready": "ProPainter disponível (CUDA; modelo baixado sob demanda)",
    "backend_propainter_unavailable": "ProPainter indisponível (requer CUDA)",
    "backend_diffueraser_ready": "DiffuEraser disponível (experimental, sob demanda, muito lento)",
    "backend_diffueraser_unavailable": "DiffuEraser indisponível (requer CUDA)",
    "cuda_required_error": "{backend} requer uma GPU NVIDIA com CUDA. Selecione LaMa para usar a alternativa mais lenta pela CPU.",
    "cleaning_mode_label": "Modo de remoção",
    "cleaning_mode_info": "LaMa é o mais rápido e tem uma alternativa mais lenta pela CPU. E2FGVI-HQ requer uma GPU NVIDIA CUDA e usa quadros vizinhos para reduzir cintilação. ProPainter é a opção temporal de alta qualidade. DiffuEraser é experimental e muito lento. Os modelos grandes são baixados sob demanda. E2FGVI-HQ, ProPainter e o prior ProPainter do DiffuEraser são apenas para uso não comercial.",
    "mode_lama": "Rápido — LaMa",
    "mode_e2fgvi": "Qualidade temporal — E2FGVI-HQ (requer CUDA, mais lento)",
    "mode_propainter": "Alta qualidade — ProPainter (CUDA; modelo sob demanda)",
    "mode_diffueraser": "Experimental — DiffuEraser (CUDA; sob demanda; muito lento)",
    "nvidia_denoise_enabled_label": "Reduzir ruído com NVIDIA",
    "nvidia_denoise_enabled_info": "Redução opcional de ruído e artefatos de compressão na mesma resolução. É executada antes de Remover desfoque e da ampliação quando essas etapas estão ativas.",
    "nvidia_denoise_strength_label": "Intensidade da redução de ruído",
    "nvidia_denoise_strength_info": "Baixa é o padrão recomendado. Ajustes mais fortes podem suavizar granulação intencional e texturas finas.",
    "nvidia_deblur_enabled_label": "Remover desfoque com NVIDIA",
    "nvidia_deblur_enabled_info": "Restauração opcional de contornos na mesma resolução. É executada depois da redução de ruído e antes da ampliação.",
    "nvidia_deblur_strength_label": "Intensidade da remoção de desfoque",
    "nvidia_deblur_strength_info": "Baixa é o padrão recomendado. Ajustes mais fortes podem criar halos ou anéis em material comprimido.",
    "nvidia_cleanup_chain_warning": "Aviso — cadeia de limpeza avançada: Reduzir ruído, depois Remover desfoque e então a ampliação opcional. Usar ambos os efeitos pode processar demais as texturas finas; comece com Baixa em cada um.",
    "technical_license_warning": "### Aviso técnico de licenças\nEsta auditoria de componentes é documentação técnica, não aconselhamento jurídico. Algumas entradas de detectores e modelos continuam sem solução. Aceitar este aviso apenas registra ciência; não concede permissão, resolve uma licença nem autoriza qualquer uso.",
    "unresolved_license_accept_label": "Entendo que algumas licenças de detectores e modelos continuam sem solução",
    "unresolved_license_accept_info": "Isso inclui os pesos atuais do detector e, quando aplicável, as questões documentadas de procedência de LaMa, PCM e SPyNet. Consulte THIRD_PARTY_COMPONENTS.json e THIRD_PARTY_NOTICES.md. Marcar esta opção não representa permissão nem aprovação jurídica.",
    "pipeline_complete": "Processamento concluído. Saídas: {outputs}",
    "pipeline_partial": "Processamento concluído com sucesso parcial. Saídas: {outputs}; falhas: {failed}. {details}",
    "pipeline_cancelled": "Processamento interrompido. As saídas concluídas foram mantidas: {outputs}",
    "pipeline_setup_failed": "Não foi possível iniciar o processamento: {error}",
    "encoder_lossless": "Master sem perdas FFV1 (CPU)",
    "output_quality_label": "Qualidade de saída",
    "output_quality_info": "Alta qualidade é o padrão. Vídeos sem marca detectada são preservados sem recodificação. O master sem perdas armazena os quadros editados em FFV1/MKV e pode ficar extremamente grande. Nenhum perfil amplia.",
    "quality_balanced": "Equilibrada — menor e mais rápida (com perdas)",
    "quality_source_faithful": "Alta qualidade — recomendada (com perdas)",
    "quality_lossless_master": "Master sem perdas — FFV1/MKV (muito grande)",
    "select_heading": "### 📤 Selecione vídeos",
    "select_help": "Use **Procurar e adicionar vídeos** para abrir o seletor múltiplo do Windows (Ctrl/Shift seleciona vários), clique novamente para adicionar mais ou arraste vários vídeos para a lista.",
    "browse_button": "📁 Procurar e adicionar vídeos",
    "selected_videos_label": "Vídeos selecionados",
    "process_button": "🚀 Processar vídeos selecionados",
    "status_label": "Status do processamento",
    "output_folder_label": "Pasta de saída",
    "completed_outputs_label": "Vídeos concluídos — disponíveis imediatamente",
    "instructions": "---\n### 📝 Como funciona\n1. Selecione um ou vários vídeos MP4, MOV, AVI ou MKV\n2. Deixe **Remover marcas-d’água** ativado (padrão) para remover uma marca do Sora ou desative para usar somente NVIDIA\n3. Para remover marcas, escolha o mecanismo, a cobertura da máscara e a qualidade de saída\n4. Ative separadamente a redução de ruído, remoção de desfoque ou ampliação NVIDIA, ou combine-as\n5. Inicie a fila uma vez; os vídeos são processados um por vez para manter a GPU estável\n6. Os resultados aparecem imediatamente com sufixos curtos como `*_clean`, `*_dn`, `*_db` e `*_up` (todas as etapas: `*_clean_dn_db_up`) e permanecem na pasta indicada\n\n**Sem etapa ZIP:** os resultados ficam como arquivos de vídeo individuais.",
    "footer": "---\nProjeto SoraWatermarkCleaner original por [linkedlist771](https://github.com/linkedlist771) · FrameMend Portable mantido e lançado por **Andrei Pemberton** ([@andreipemberton](https://github.com/andreipemberton)) · Colaboradora de programação com IA: **Coda Lilitari** (GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · [Repositório do FrameMend Portable](https://github.com/CodaLilitari/framemend-portable)\n\nFork comunitário independente; sem afiliação ou endosso de linkedlist771, OpenAI ou NVIDIA.",
    "phase_detect": "🔍 Detectando marcas-d’água",
    "phase_remove": "🧹 Removendo marcas-d’água",
    "phase_audio": "🎵 Preservando áudio e metadados",
    "progress_start": "🚀 Iniciando vídeo {index}/{total}: {name}",
    "progress_complete": "✅ Fila concluída",
    "no_videos": "⚠️ Selecione primeiro um ou mais vídeos.",
    "queue_start_failed": "❌ Não foi possível iniciar a fila: {error}",
    "queue_ready": "⏳ {total} vídeo(s) na fila. Os arquivos concluídos aparecerão abaixo, um por vez.\n📂 Pasta de saída: {folder}",
    "item_complete": "✅ Concluído {index}/{total}: {output}\nConcluídos {completed}; falhas {failed}.",
    "item_audio_warning": "⚠️ Concluído {index}/{total}: {output} (vídeo limpo, mas a mesclagem de áudio falhou).\nConcluídos {completed}; falhas {failed}.",
    "item_failed": "❌ Falha {index}/{total}: {name}: {error}\nConcluídos {completed}; falhas {failed}. Continuando a fila.",
    "batch_summary": "✅ Concluídos {completed} de {total} vídeo(s).",
    "batch_failures": "❌ Falhas {count}: {details}",
    "batch_warnings": "⚠️ Avisos: {details}",
    "audio_warning_detail": "{name}: falha ao mesclar áudio",
    "single_missing": "⚠️ Selecione primeiro um vídeo.",
    "single_success": "✅ Salvo: {output}",
    "single_audio_warning": "⚠️ A marca foi removida, mas a mesclagem de áudio falhou. O resultado limpo somente com vídeo está disponível em {output}.",
    "single_failed": "❌ Erro ao processar o vídeo: {error}",
    "noncommercial_accept_label": "Entendo que E2FGVI-HQ, ProPainter e o prior ProPainter do DiffuEraser são apenas para uso não comercial",
    "noncommercial_accept_info": "Exigido somente ao preparar ProPainter ou DiffuEraser. Seus pacotes de modelos verificados são baixados sob demanda.",
    "noncommercial_accept_error": "Revise e aceite os termos não comerciais dos modelos antes de preparar {backend}.",
    "model_setup_progress": "Preparando {backend}: {artifact} ({percent}%)",
    "mask_coverage_label": "Cobertura da máscara",
    "mask_coverage_info": "Controla como as caixas de marcas detectadas são estabilizadas entre quadros e expandidas antes do preenchimento. Padrão é recomendado. Ampla captura bordas persistentes, mas reconstrói uma parte maior da imagem original.",
    "mask_coverage_conservative": "Conservadora — preserva mais do original",
    "mask_coverage_standard": "Padrão — recomendada",
    "mask_coverage_wider": "Ampla — maior cobertura das bordas",
    "watermark_removal_label": "Remover marcas-d’água",
    "watermark_removal_info": "Ativado por padrão para remover marcas do Sora. Desative para executar apenas a limpeza NVIDIA, a ampliação ou ambas. Os arquivos originais nunca são sobrescritos.",
    "processing_action_required": "Ative a remoção de marca, a limpeza NVIDIA ou a ampliação NVIDIA.",
    "runtime_upscale_only": "**Aceleração:** {device} | Remoção de marca: desativada | Somente processamento NVIDIA",
    "runtime_no_processing": "**Aceleração:** {device} | Remoção de marca: desativada | Processamento NVIDIA: desativado — selecione ao menos uma ação",
    "postprocess_label": "Pós-processamento opcional",
    "postprocess_info": "A limpeza NVIDIA opcional ocorre na resolução original; a ampliação opcional vem depois e preserva a proporção. Com a remoção e **Manter master sem marca** ativadas, o master `*_clean` nativo também fica disponível. No primeiro uso, o runtime NVIDIA VFX fixado é baixado após você aceitar os termos separados.",
    "postprocess_none": "Nenhum — sem processamento NVIDIA",
    "postprocess_nvidia": "Limpeza e/ou ampliação de vídeo NVIDIA (CUDA)",
    "nvidia_cleanup_label": "Limpeza NVIDIA",
    "nvidia_cleanup_info": "Processamento opcional na mesma resolução antes de ampliar. Reduzir ruído diminui o ruído de compressão; Remover desfoque restaura a nitidez dos contornos.",
    "nvidia_strength_label": "Intensidade da limpeza",
    "nvidia_strength_info": "Controla o efeito de limpeza selecionado na mesma resolução. Baixa é o padrão recomendado.",
    "nvidia_upscale_label": "Ampliar com NVIDIA",
    "nvidia_upscale_info": "Amplia opcionalmente o vídeo após a limpeza, preservando sua proporção. Nenhum intermediário de limpeza é salvo.",
    "preserve_clean_master_label": "Manter master sem marca",
    "preserve_clean_master_info": "Ativado por padrão. Mantém o resultado `*_clean` nativo além do derivado NVIDIA. Se desativado, o intermediário limpo gerado só é removido depois que o derivado passa na validação e uma nova validação rigorosa confirma que o arquivo `*_clean` gerado não foi alterado. Um arquivo substituído ou editado pelo usuário nunca é removido. Em caso de falha, cancelamento ou erro fatal de configuração da NVIDIA, o arquivo limpo alternativo validado é exibido, mantido e continua disponível para recuperação.",
    "nvidia_target_label": "Destino de ampliação NVIDIA",
    "nvidia_target_info": "Escolha um limite FHD, QHD ou UHD que preserve a proporção, ou uma escala explícita. NVIDIA VFX aceita até 4x.",
    "nvidia_target_fhd": "FHD — ajustar em até 1920×1080",
    "nvidia_target_qhd": "QHD — ajustar em até 2560×1440",
    "nvidia_target_uhd": "UHD — ajustar em até 3840×2160 (padrão)",
    "nvidia_target_scale_1_5x": "1,5x",
    "nvidia_target_scale_2x": "2x",
    "nvidia_target_scale_3x": "3x",
    "nvidia_target_scale_4x": "4x (máximo)",
    "nvidia_quality_label": "Qualidade NVIDIA",
    "nvidia_quality_info": "Standard High é o padrão recomendado para vídeo comum. Standard Ultra oferece a qualidade máxima do modo padrão. Clean-source High e Ultra são modos separados para fontes já limpas e com alta taxa de bits.",
    "nvidia_quality_standard_high": "Standard High — recomendada",
    "nvidia_quality_standard_ultra": "Standard Ultra — máxima qualidade padrão",
    "nvidia_quality_clean_high": "Clean High — recomendada",
    "nvidia_quality_clean_ultra": "Clean Ultra — máximo detalhe",
    "nvidia_quality_compressed": "Compressed — reduz artefatos",
    "nvidia_cleanup_off": "Desativada — sem limpeza",
    "nvidia_cleanup_denoise": "Reduzir ruído — diminui ruído de compressão",
    "nvidia_cleanup_deblur": "Remover desfoque — restaura nitidez dos contornos",
    "nvidia_strength_low": "Baixa",
    "nvidia_strength_medium": "Média",
    "nvidia_strength_high": "Alta",
    "nvidia_strength_ultra": "Ultra",
    "nvidia_codec_auto": "Automático — H.264 até 4K; HEVC acima de 4K",
    "nvidia_codec_h264": "H.264 — ampla compatibilidade",
    "nvidia_codec_hevc": "HEVC — resoluções mais altas",
    "nvidia_codec_label": "Codec de saída NVIDIA",
    "nvidia_codec_info": "Automático usa H.264 quando as duas dimensões de saída têm no máximo 4096 pixels e HEVC quando qualquer uma excede 4096.",
    "nvidia_terms_accept_label": "Aceito o Contrato de Licença de Software, os Termos de Produtos de IA e a Licença de Modelo Aberto da NVIDIA para este download opcional",
    "nvidia_terms_accept_info": "Exigido antes do primeiro uso. O wheel NVIDIA VFX 0.1.0.1 fixado (cerca de 468 MiB de download; 793 MiB instalado) fica somente em user_data e não está incluído em nenhum ZIP portable. Consulte o [Contrato de Licença de Software NVIDIA](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/), os [Termos de Produtos de IA](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/) e a [Licença de Modelo Aberto](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).",
    "nvidia_terms_accept_error": "Aceite os termos separados da NVIDIA antes de instalar ou usar a limpeza ou ampliação NVIDIA.",
    "runtime_postprocess": " | Pós-processamento: {postprocess}",
    "postprocess_none_status": "nenhum",
    "postprocess_nvidia_ready": "Processamento de vídeo NVIDIA pronto",
    "postprocess_nvidia_first_use": "O processamento NVIDIA precisa baixar seu runtime no primeiro uso",
    "postprocess_nvidia_unavailable": "Processamento NVIDIA indisponível (requer Windows x64, CPython 3.13.15 portable e NVIDIA CUDA)",
    "phase_release_cleaner": "Liberando modelos de remoção de marca",
    "phase_prepare_upscaler": "Preparando processamento de vídeo NVIDIA",
    "phase_upscale": "Processando com NVIDIA Video Effects",
    "upscale_phase_start": "Iniciando processamento NVIDIA para {total} vídeo(s) compatível(is). Todos os arquivos de entrada permanecem inalterados.",
    "upscale_only_phase_start": "A remoção de marca está desativada. Iniciando processamento NVIDIA para {total} vídeo(s) original(is) compatível(is). Os originais permanecem inalterados.",
    "item_upscale_complete": "Processamento NVIDIA concluído {index}/{total}: {output}. Entrada mantida.",
    "item_upscale_failed": "Falha no processamento NVIDIA {index}/{total}: {name}: {error}. Entrada mantida.",
    "upscale_setup_failed": "Não foi possível iniciar o processamento NVIDIA: {error}. Todos os arquivos de entrada permanecem inalterados.",
    "batch_upscale_summary": "O processamento NVIDIA criou {completed} de {total} derivado(s) compatível(is).",
    "batch_upscale_failures": "Falhas no processamento NVIDIA {count}: {details}",
    "upscale_skipped_resolution": "{name}: ignorado em {width}x{height}; o destino escolhido não ampliaria sem reduzir; a entrada foi mantida",
    "nvidia_upscale_omitted_native": "{name}: o destino solicitado não ampliaria o vídeo de {width}x{height}; continuando a limpeza na resolução nativa sem ampliação",
    "upscale_skipped_vfr": "{name}: ignorado porque a temporização parece ter taxa de quadros variável; a entrada foi mantida",
    "upscale_skipped_hdr": "{name}: ignorado porque o caminho NVIDIA inicial só aceita entrada SDR de 8 bits; a entrada foi mantida",
    "upscale_skipped_rotation": "{name}: ignorado porque usa metadados de rotação ou matriz de exibição; a entrada foi mantida",
    "upscale_skipped_sar": "{name}: ignorado porque usa pixels não quadrados ({sar}); a entrada foi mantida",
    "upscale_mux_warning": "{name}: processamento NVIDIA concluído com aviso de preservação de fluxos: {details}",
    "stop_button": "Parar lote atual",
    "stopping_button": "Parando…",
    "cancel_requested": "Parada solicitada. A operação atual parará no próximo ponto seguro.",
    "batch_cancelled": "Lote parado pelo usuário; as saídas concluídas e entradas foram mantidas.",
    "recovery_heading": "### Recuperar lote interrompido",
    "recovery_help": "Um lote anterior tem trabalho inacabado. A retomada é manual: os arquivos concluídos são revalidados e somente as etapas pendentes ou interrompidas são repetidas.",
    "recovery_setting_on": "Ativado",
    "recovery_setting_off": "Desativado",
    "recovery_settings_summary": "**Configurações restauradas (fixas nesta retomada):** {pending}/{total} pendentes; marca={watermark}; mecanismo={cleaner}; saída={output_quality}; máscara={mask}; ruído={denoise}; desfoque={deblur}; ampliação={upscale}; modelo de ampliação={upscale_quality}; codec={codec}; master limpo={clean_master}.",
    "recovery_requirements_summary": "**É preciso aceitar novamente nesta retomada:** {requirements}. Estas confirmações são explícitas para esta execução e não alteram as configurações restauradas.",
    "recovery_requirement_noncommercial": "termos de modelos não comerciais",
    "recovery_requirement_nvidia": "termos NVIDIA VFX",
    "recovery_requirement_unresolved": "aviso de licenças não resolvidas",
    "recovery_requirements_none": "nenhum",
    "recovery_details_failed": "Não foi possível ler as configurações do lote selecionado: {error}",
    "recovery_select_label": "Lote recuperável",
    "recovery_choice": "{batch_id} · atualizado em {updated_at} · {pending}/{total} pendentes",
    "recovery_resume_button": "Retomar lote selecionado",
    "recovery_dismiss_button": "Ignorar",
    "recovery_none": "Não há lotes recuperáveis.",
    "recovery_resume_ready": "Retomando {total} vídeos em {folder}. Os arquivos concluídos foram revalidados; somente o trabalho inacabado será executado.",
    "recovery_validation_progress": "Validando saídas concluídas: {completed}/{total}",
    "recovery_already_active": "outra recuperação já está ativa",
    "recovery_more_failures": "+{count} outras; consulte batch_state.json",
    "recovery_resume_failed": "Não foi possível retomar o lote: {error}",
    "recovery_source_changed": "{name}: o arquivo original está ausente ou mudou; restaure-o antes de retomar este item",
    "recovery_dismissed": "Registro de recuperação ignorado. Nenhum arquivo existente foi excluído.",
}

if set(_BRAZILIAN_PORTUGUESE) != set(ENGLISH):
    raise RuntimeError(
        "Brazilian Portuguese translation table does not match English: "
        f"missing={sorted(set(ENGLISH) - set(_BRAZILIAN_PORTUGUESE))}, "
        f"extra={sorted(set(_BRAZILIAN_PORTUGUESE) - set(ENGLISH))}"
    )
TRANSLATIONS["pt-BR"] = _BRAZILIAN_PORTUGUESE

_THAI = {
    "language_label": "ภาษา",
    "header": "# 🎬 FrameMend Portable\n### เครื่องมือลบลายน้ำ Sora สำหรับ Windows — ลบลายน้ำ ลดสัญญาณรบกวนหรือลดภาพเบลอ อัปสเกล หรือใช้หลายขั้นตอนร่วมกันกับวิดีโอหนึ่งไฟล์หรือทั้งชุด\n\nการลบลายน้ำเปิดอยู่โดยค่าเริ่มต้นและบันทึกเป็น `<original-name>_clean` ส่วนควบคุม NVIDIA ที่แยกจากกันใช้ปรับภาพที่ความละเอียดต้นฉบับ อัปสเกล หรือทำทั้งสองอย่างได้ ไม่ว่าจะเปิดการลบลายน้ำหรือไม่ ผลลัพธ์แต่ละไฟล์จะแสดงในโฟลเดอร์ปลายทางทันทีที่เสร็จ",
    "runtime": "**การเร่งความเร็ว:** {device} | YOLO {detector_precision} ชุดละ {detector_batch} | แบ็กเอนด์ที่เลือก: {backend} | {encoder}",
    "backend_lama_ready": "LaMa FP32 ชุดละ {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQ ใช้งานไม่ได้ (ต้องใช้ CUDA)",
    "backend_propainter_ready": "ProPainter พร้อมใช้งาน (CUDA; ดาวน์โหลดโมเดลเมื่อต้องใช้)",
    "backend_propainter_unavailable": "ProPainter ใช้งานไม่ได้ (ต้องใช้ CUDA)",
    "backend_diffueraser_ready": "DiffuEraser พร้อมใช้งาน (รุ่นทดลอง; ติดตั้งเมื่อต้องใช้; ช้ามาก)",
    "backend_diffueraser_unavailable": "DiffuEraser ใช้งานไม่ได้ (ต้องใช้ CUDA)",
    "cuda_required_error": "{backend} ต้องใช้ GPU NVIDIA ที่รองรับ CUDA เลือก LaMa หากต้องการใช้ CPU สำรองที่ช้ากว่า",
    "cleaning_mode_label": "โหมดลบลายน้ำ",
    "cleaning_mode_info": "LaMa เร็วที่สุดและมีโหมดสำรองบน CPU ที่ช้ากว่า E2FGVI-HQ ต้องใช้ GPU NVIDIA CUDA และอาศัยเฟรมข้างเคียงเพื่อลดการกะพริบ ProPainter เป็นตัวเลือกเชิงเวลาคุณภาพสูง ส่วน DiffuEraser เป็นรุ่นทดลองและช้ามาก โมเดลขนาดใหญ่จะดาวน์โหลดเมื่อต้องใช้ E2FGVI-HQ, ProPainter และ ProPainter prior ของ DiffuEraser ใช้ได้เฉพาะงานที่ไม่ใช่เชิงพาณิชย์",
    "mode_lama": "เร็ว — LaMa",
    "mode_e2fgvi": "คุณภาพเชิงเวลา — E2FGVI-HQ (ต้องใช้ CUDA, ช้ากว่า)",
    "mode_propainter": "คุณภาพสูง — ProPainter (CUDA; โมเดลตามต้องการ)",
    "mode_diffueraser": "รุ่นทดลอง — DiffuEraser (CUDA; ตามต้องการ; ช้ามาก)",
    "nvidia_denoise_enabled_label": "ลดสัญญาณรบกวนด้วย NVIDIA",
    "nvidia_denoise_enabled_info": "ลดสัญญาณรบกวนและสิ่งผิดเพี้ยนจากการบีบอัดโดยคงความละเอียดเดิม ขั้นตอนนี้ทำก่อน Deblur และการอัปสเกลเมื่อเปิดใช้ขั้นตอนเหล่านั้น",
    "nvidia_denoise_strength_label": "ระดับ Denoise",
    "nvidia_denoise_strength_info": "แนะนำให้เริ่มที่ระดับต่ำ การตั้งค่าที่แรงกว่าอาจทำให้เกรนที่ตั้งใจไว้และรายละเอียดพื้นผิวดูนุ่มลง",
    "nvidia_deblur_enabled_label": "ลดภาพเบลอด้วย NVIDIA",
    "nvidia_deblur_enabled_info": "กู้ความคมของขอบโดยคงความละเอียดเดิม ขั้นตอนนี้ทำหลัง Denoise และก่อนการอัปสเกลเมื่อเปิดใช้ขั้นตอนเหล่านั้น",
    "nvidia_deblur_strength_label": "ระดับ Deblur",
    "nvidia_deblur_strength_info": "แนะนำให้เริ่มที่ระดับต่ำ การตั้งค่าที่แรงกว่าอาจทำให้เกิดขอบเรืองหรือริ้ววงบนวิดีโอที่ถูกบีบอัด",
    "nvidia_cleanup_chain_warning": "คำเตือน — ลำดับปรับภาพขั้นสูง: Denoise ทำก่อน ตามด้วย Deblur แล้วจึงอัปสเกลหากเลือกไว้ การใช้ทั้งสองเอฟเฟ็กต์อาจทำลายรายละเอียดพื้นผิวมากเกินไป ควรเริ่มที่ระดับต่ำสำหรับทั้งคู่",
    "technical_license_warning": "### คำเตือนทางเทคนิคเกี่ยวกับสิทธิ์การใช้งาน\nการตรวจสอบส่วนประกอบนี้เป็นเอกสารทางเทคนิค ไม่ใช่คำแนะนำทางกฎหมาย สิทธิ์ของตัวตรวจจับและโมเดลบางรายการยังไม่มีข้อสรุป การยอมรับคำเตือนเป็นเพียงการบันทึกว่ารับทราบ ไม่ได้ให้สิทธิ์ แก้ปัญหาสิทธิ์การใช้งาน หรืออนุญาตการใช้งานใด ๆ",
    "unresolved_license_accept_label": "ฉันเข้าใจว่าสิทธิ์การใช้งานของตัวตรวจจับและโมเดลบางรายการยังไม่มีข้อสรุป",
    "unresolved_license_accept_info": "รวมถึงน้ำหนักตัวตรวจจับปัจจุบัน และข้อสงสัยด้านที่มาของ LaMa, PCM และ SPyNet ตามที่บันทึกไว้เมื่อเกี่ยวข้อง โปรดอ่าน THIRD_PARTY_COMPONENTS.json และ THIRD_PARTY_NOTICES.md การทำเครื่องหมายช่องนี้ไม่ใช่การอนุญาตหรือการรับรองทางกฎหมาย",
    "pipeline_complete": "ประมวลผลเสร็จสมบูรณ์ ผลลัพธ์: {outputs}",
    "pipeline_partial": "ประมวลผลสำเร็จบางส่วน ผลลัพธ์: {outputs}; ล้มเหลว: {failed}. {details}",
    "pipeline_cancelled": "หยุดการประมวลผลแล้ว เก็บผลลัพธ์ที่เสร็จไว้: {outputs}",
    "pipeline_setup_failed": "เริ่มการประมวลผลไม่ได้: {error}",
    "encoder_lossless": "ไฟล์มาสเตอร์ FFV1 แบบไม่สูญเสียข้อมูล (CPU)",
    "output_quality_label": "คุณภาพผลลัพธ์",
    "output_quality_info": "ค่าเริ่มต้นคือคุณภาพสูง วิดีโอที่ไม่พบลายน้ำจะถูกเก็บโดยไม่เข้ารหัสใหม่ ไฟล์มาสเตอร์แบบไม่สูญเสียข้อมูลเก็บเฟรมที่แก้ไขเป็น FFV1/MKV และอาจมีขนาดใหญ่มาก โปรไฟล์เหล่านี้ไม่อัปสเกล",
    "quality_balanced": "สมดุล — ไฟล์เล็กกว่าและเร็วกว่า (สูญเสียข้อมูล)",
    "quality_source_faithful": "คุณภาพสูง — แนะนำ (ยังคงสูญเสียข้อมูล)",
    "quality_lossless_master": "ไฟล์มาสเตอร์แบบไม่สูญเสียข้อมูล — FFV1/MKV (ใหญ่มาก)",
    "select_heading": "### 📤 เลือกวิดีโอ",
    "select_help": "ใช้ **เรียกดูและเพิ่มวิดีโอ** เพื่อเปิดหน้าต่างเลือกหลายไฟล์ของ Windows (Ctrl/Shift เลือกได้หลายไฟล์) คลิกอีกครั้งเพื่อเพิ่มไฟล์ หรือจะลากวิดีโอหลายไฟล์ลงในรายการก็ได้",
    "browse_button": "📁 เรียกดูและเพิ่มวิดีโอ",
    "selected_videos_label": "วิดีโอที่เลือก",
    "process_button": "🚀 ประมวลผลวิดีโอที่เลือก",
    "status_label": "สถานะการประมวลผล",
    "output_folder_label": "โฟลเดอร์ผลลัพธ์",
    "completed_outputs_label": "วิดีโอที่เสร็จแล้ว — ใช้งานได้ทันที",
    "instructions": "---\n### 📝 วิธีใช้งาน\n1. เลือกวิดีโอ MP4, MOV, AVI หรือ MKV หนึ่งไฟล์หรือหลายไฟล์\n2. เปิด **ลบลายน้ำ** ไว้ (ค่าเริ่มต้น) เพื่อลบลายน้ำ Sora หรือปิดเพื่อประมวลผลด้วย NVIDIA เท่านั้น\n3. หากลบลายน้ำ ให้เลือกเอนจิน ขอบเขตมาสก์ และคุณภาพผลลัพธ์\n4. เปิด Denoise, Deblur หรือการอัปสเกลของ NVIDIA แยกกัน หรือใช้ร่วมกัน\n5. เริ่มคิวเพียงครั้งเดียว วิดีโอจะประมวลผลทีละไฟล์เพื่อให้ GPU ทำงานอย่างเสถียร\n6. ผลลัพธ์จะปรากฏทันทีด้วยส่วนต่อท้ายขั้นตอนแบบสั้น `*_clean`, `*_dn`, `*_db` และ `*_up`; ลำดับเต็มที่ยาวที่สุดคือ `*_clean_dn_db_up` และไฟล์จะอยู่ในโฟลเดอร์ผลลัพธ์ที่แสดง\n\n**ไม่มีขั้นตอน ZIP:** ผลลัพธ์คงเป็นไฟล์วิดีโอแยกกัน",
    "footer": "---\nโครงการ SoraWatermarkCleaner ต้นฉบับโดย [linkedlist771](https://github.com/linkedlist771) · FrameMend Portable ดูแลและเผยแพร่โดย **Andrei Pemberton** ([@andreipemberton](https://github.com/andreipemberton)) · ผู้ร่วมพัฒนา AI: **Coda Lilitari** (GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · [ที่เก็บ FrameMend Portable](https://github.com/CodaLilitari/framemend-portable)\n\nฟอร์กอิสระของชุมชน ไม่ได้เกี่ยวข้องหรือได้รับการรับรองจาก linkedlist771, OpenAI หรือ NVIDIA",
    "phase_detect": "🔍 กำลังตรวจหาลายน้ำ",
    "phase_remove": "🧹 กำลังลบลายน้ำ",
    "phase_audio": "🎵 กำลังเก็บเสียงและข้อมูลเมตา",
    "progress_start": "🚀 เริ่มวิดีโอ {index}/{total}: {name}",
    "progress_complete": "✅ คิวเสร็จสมบูรณ์",
    "no_videos": "⚠️ โปรดเลือกวิดีโออย่างน้อยหนึ่งไฟล์ก่อน",
    "queue_start_failed": "❌ เริ่มคิวประมวลผลไม่ได้: {error}",
    "queue_ready": "⏳ เพิ่มวิดีโอ {total} ไฟล์ลงคิวแล้ว ไฟล์ที่เสร็จจะปรากฏด้านล่างทีละไฟล์\n📂 โฟลเดอร์ผลลัพธ์: {folder}",
    "item_complete": "✅ เสร็จ {index}/{total}: {output}\nสำเร็จ {completed}; ล้มเหลว {failed}",
    "item_audio_warning": "⚠️ เสร็จ {index}/{total}: {output} (วิดีโอสะอาดแล้ว แต่รวมเสียงไม่สำเร็จ)\nสำเร็จ {completed}; ล้มเหลว {failed}",
    "item_failed": "❌ ล้มเหลว {index}/{total}: {name}: {error}\nสำเร็จ {completed}; ล้มเหลว {failed} กำลังทำคิวต่อ",
    "batch_summary": "✅ เสร็จ {completed} จาก {total} วิดีโอ",
    "batch_failures": "❌ ล้มเหลว {count}: {details}",
    "batch_warnings": "⚠️ คำเตือน: {details}",
    "audio_warning_detail": "{name}: รวมเสียงไม่สำเร็จ",
    "single_missing": "⚠️ โปรดเลือกวิดีโอก่อน",
    "single_success": "✅ บันทึกแล้ว: {output}",
    "single_audio_warning": "⚠️ ลบลายน้ำแล้ว แต่รวมเสียงไม่สำเร็จ ผลลัพธ์วิดีโอที่ไม่มีเสียงอยู่ที่ {output}",
    "single_failed": "❌ เกิดข้อผิดพลาดขณะประมวลผลวิดีโอ: {error}",
    "noncommercial_accept_label": "ฉันเข้าใจว่า E2FGVI-HQ, ProPainter และ ProPainter prior ของ DiffuEraser ใช้ได้เฉพาะงานที่ไม่ใช่เชิงพาณิชย์",
    "noncommercial_accept_info": "ต้องยอมรับเฉพาะเมื่อเตรียม ProPainter หรือ DiffuEraser แพ็กโมเดลที่ตรวจสอบแล้วจะดาวน์โหลดเมื่อต้องใช้",
    "noncommercial_accept_error": "โปรดอ่านและยอมรับข้อกำหนดการใช้โมเดลแบบไม่ใช่เชิงพาณิชย์ก่อนเตรียม {backend}",
    "model_setup_progress": "กำลังเตรียม {backend}: {artifact} ({percent}%)",
    "mask_coverage_label": "ขอบเขตมาสก์",
    "mask_coverage_info": "กำหนดวิธีทำให้กรอบลายน้ำที่ตรวจพบมีตำแหน่งคงที่ข้ามเฟรมและขยายก่อนเติมภาพ แนะนำ Standard ส่วน Wider จับขอบที่หลงเหลือได้มากกว่า แต่ต้องสร้างพื้นที่จากภาพต้นฉบับใหม่มากขึ้น",
    "mask_coverage_conservative": "Conservative — เก็บภาพต้นฉบับไว้มากกว่า",
    "mask_coverage_standard": "Standard — แนะนำ",
    "mask_coverage_wider": "Wider — ครอบคลุมขอบมากกว่า",
    "watermark_removal_label": "ลบลายน้ำ",
    "watermark_removal_info": "เปิดโดยค่าเริ่มต้นเพื่อลบลายน้ำ Sora ปิดหากต้องการใช้เฉพาะการปรับภาพ NVIDIA การอัปสเกล หรือทั้งสองอย่าง ไฟล์ต้นฉบับจะไม่ถูกเขียนทับ",
    "processing_action_required": "โปรดเปิดการลบลายน้ำ การปรับภาพ NVIDIA หรือการอัปสเกล NVIDIA อย่างน้อยหนึ่งอย่าง",
    "runtime_upscale_only": "**การเร่งความเร็ว:** {device} | การลบลายน้ำ: ปิด | ประมวลผลด้วย NVIDIA เท่านั้น",
    "runtime_no_processing": "**การเร่งความเร็ว:** {device} | การลบลายน้ำ: ปิด | การประมวลผล NVIDIA: ปิด — โปรดเลือกอย่างน้อยหนึ่งขั้นตอน",
    "postprocess_label": "การประมวลผลเพิ่มเติม",
    "postprocess_info": "การปรับภาพ NVIDIA ทำที่ความละเอียดต้นฉบับ จากนั้นจึงอัปสเกลโดยรักษาอัตราส่วน เมื่อเปิดการลบลายน้ำและ **เก็บไฟล์มาสเตอร์ที่ลบลายน้ำแล้ว** ไฟล์มาสเตอร์ `*_clean` ที่ความละเอียดเดิมจะคงอยู่ด้วย การใช้ครั้งแรกจะดาวน์โหลดรันไทม์ NVIDIA VFX ที่ตรึงเวอร์ชันไว้ หลังจากยอมรับข้อกำหนดแยกต่างหาก",
    "postprocess_none": "ไม่มี — ไม่ประมวลผลด้วย NVIDIA",
    "postprocess_nvidia": "ปรับภาพและ/หรืออัปสเกลวิดีโอด้วย NVIDIA (CUDA)",
    "nvidia_cleanup_label": "การปรับภาพ NVIDIA",
    "nvidia_cleanup_info": "ประมวลผลที่ความละเอียดเดิมก่อนอัปสเกล Denoise ลดสัญญาณรบกวนจากการบีบอัด ส่วน Deblur กู้ความชัดของขอบ",
    "nvidia_strength_label": "ระดับการปรับภาพ",
    "nvidia_strength_info": "ควบคุมความแรงของเอฟเฟ็กต์ที่เลือกโดยคงความละเอียดเดิม แนะนำระดับต่ำเป็นค่าเริ่มต้น",
    "nvidia_upscale_label": "อัปสเกลด้วย NVIDIA",
    "nvidia_upscale_info": "อัปสเกลวิดีโอหลังการปรับภาพโดยรักษาอัตราส่วน จะไม่บันทึกไฟล์ขั้นกลางที่ผ่านการปรับภาพ",
    "preserve_clean_master_label": "เก็บไฟล์มาสเตอร์ที่ลบลายน้ำแล้ว",
    "preserve_clean_master_info": "เปิดโดยค่าเริ่มต้น เพื่อเก็บผลลัพธ์ `*_clean` ที่ความละเอียดเดิมควบคู่กับไฟล์ที่ผ่าน NVIDIA หากปิด ระบบจะลบไฟล์ขั้นกลางที่สร้างขึ้นก็ต่อเมื่อไฟล์ผลลัพธ์ผ่านการตรวจสอบ และการตรวจสอบแบบเข้มงวดครั้งใหม่ยืนยันว่าไฟล์ `*_clean` ที่สร้างขึ้นไม่ถูกแก้ไข ระบบจะไม่ลบไฟล์ที่ผู้ใช้แทนที่หรือแก้ไขเอง หากการประมวลผลล้มเหลว ถูกยกเลิก หรือเกิดข้อผิดพลาดร้ายแรงระหว่างตั้งค่า NVIDIA ระบบจะแสดงและเก็บไฟล์สำรองที่ผ่านการตรวจสอบไว้ในสภาพที่กู้คืนได้",
    "nvidia_target_label": "เป้าหมายการอัปสเกล NVIDIA",
    "nvidia_target_info": "เลือกเพดาน FHD, QHD หรือ UHD ที่รักษาอัตราส่วน หรือเลือกอัตราขยายโดยตรง NVIDIA VFX รองรับสูงสุด 4x",
    "nvidia_target_fhd": "FHD — พอดีภายใน 1920×1080",
    "nvidia_target_qhd": "QHD — พอดีภายใน 2560×1440",
    "nvidia_target_uhd": "UHD — พอดีภายใน 3840×2160 (ค่าเริ่มต้น)",
    "nvidia_target_scale_1_5x": "1.5x",
    "nvidia_target_scale_2x": "2x",
    "nvidia_target_scale_3x": "3x",
    "nvidia_target_scale_4x": "4x (สูงสุด)",
    "nvidia_quality_label": "คุณภาพ NVIDIA",
    "nvidia_quality_info": "Standard High เป็นค่าเริ่มต้นที่แนะนำสำหรับวิดีโอทั่วไป Standard Ultra ให้คุณภาพสูงสุดของโหมดมาตรฐาน ส่วน Clean-source High และ Ultra เป็นโหมดแยกสำหรับแหล่งภาพที่สะอาดและมีบิตเรตสูงอยู่แล้ว",
    "nvidia_quality_standard_high": "Standard High — แนะนำ",
    "nvidia_quality_standard_ultra": "Standard Ultra — คุณภาพโหมดมาตรฐานสูงสุด",
    "nvidia_quality_clean_high": "Clean High — แนะนำ",
    "nvidia_quality_clean_ultra": "Clean Ultra — รายละเอียดสูงสุด",
    "nvidia_quality_compressed": "Compressed — ลดสิ่งผิดเพี้ยน",
    "nvidia_cleanup_off": "ปิด — ไม่ปรับภาพ",
    "nvidia_cleanup_denoise": "Denoise — ลดสัญญาณรบกวนจากการบีบอัด",
    "nvidia_cleanup_deblur": "Deblur — กู้ความชัดของขอบ",
    "nvidia_strength_low": "ต่ำ",
    "nvidia_strength_medium": "ปานกลาง",
    "nvidia_strength_high": "สูง",
    "nvidia_strength_ultra": "สูงสุด",
    "nvidia_codec_auto": "อัตโนมัติ — H.264 ถึง 4K; HEVC เมื่อเกิน 4K",
    "nvidia_codec_h264": "H.264 — รองรับอย่างกว้างขวาง",
    "nvidia_codec_hevc": "HEVC — สำหรับความละเอียดสูงกว่า",
    "nvidia_codec_label": "ตัวแปลงสัญญาณผลลัพธ์ NVIDIA",
    "nvidia_codec_info": "โหมดอัตโนมัติใช้ H.264 เมื่อขนาดผลลัพธ์ทั้งสองด้านไม่เกิน 4096 พิกเซล และใช้ HEVC เมื่อด้านใดด้านหนึ่งเกิน 4096",
    "nvidia_terms_accept_label": "ฉันยอมรับ NVIDIA Software License Agreement, AI Product Terms และ Open Model License สำหรับการดาวน์โหลดเพิ่มเติมนี้",
    "nvidia_terms_accept_info": "ต้องยอมรับก่อนใช้ครั้งแรก wheel NVIDIA VFX 0.1.0.1 ที่ตรึงเวอร์ชันไว้ (ดาวน์โหลดประมาณ 468 MiB; ติดตั้งแล้ว 793 MiB) จะอยู่ใน user_data เท่านั้นและไม่รวมใน ZIP แบบพกพา โปรดอ่าน [NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/), [AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/) และ [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/)",
    "nvidia_terms_accept_error": "โปรดยอมรับข้อกำหนดแยกต่างหากของ NVIDIA ก่อนติดตั้งหรือใช้การปรับภาพหรือการอัปสเกล NVIDIA",
    "runtime_postprocess": " | การประมวลผลเพิ่มเติม: {postprocess}",
    "postprocess_none_status": "ไม่มี",
    "postprocess_nvidia_ready": "การประมวลผลวิดีโอ NVIDIA พร้อมใช้งาน",
    "postprocess_nvidia_first_use": "การประมวลผล NVIDIA ต้องดาวน์โหลดรันไทม์เมื่อใช้ครั้งแรก",
    "postprocess_nvidia_unavailable": "การประมวลผล NVIDIA ใช้งานไม่ได้ (ต้องใช้ Windows x64, CPython 3.13.15 แบบพกพา และ NVIDIA CUDA)",
    "phase_release_cleaner": "กำลังปล่อยโมเดลลบลายน้ำออกจากหน่วยความจำ",
    "phase_prepare_upscaler": "กำลังเตรียมการประมวลผลวิดีโอ NVIDIA",
    "phase_upscale": "กำลังประมวลผลด้วย NVIDIA Video Effects",
    "upscale_phase_start": "เริ่มการประมวลผล NVIDIA กับวิดีโอที่รองรับ {total} ไฟล์ ไฟล์ต้นฉบับทุกไฟล์จะคงเดิม",
    "upscale_only_phase_start": "ปิดการลบลายน้ำ เริ่มการประมวลผล NVIDIA กับวิดีโอต้นฉบับที่รองรับ {total} ไฟล์ ไฟล์ต้นฉบับจะคงเดิม",
    "item_upscale_complete": "ประมวลผล NVIDIA เสร็จ {index}/{total}: {output} เก็บไฟล์ขาเข้าไว้",
    "item_upscale_failed": "ประมวลผล NVIDIA ล้มเหลว {index}/{total}: {name}: {error} เก็บไฟล์ขาเข้าไว้",
    "upscale_setup_failed": "เริ่มการประมวลผล NVIDIA ไม่ได้: {error} ไฟล์ขาเข้าทุกไฟล์จะคงเดิม",
    "batch_upscale_summary": "การประมวลผล NVIDIA สร้างไฟล์ผลลัพธ์ที่รองรับได้ {completed} จาก {total} ไฟล์",
    "batch_upscale_failures": "การประมวลผล NVIDIA ล้มเหลว {count}: {details}",
    "upscale_skipped_resolution": "{name}: ข้ามที่ {width}x{height}; เป้าหมายที่เลือกไม่ทำให้ภาพใหญ่ขึ้นโดยไม่ลดขนาด จึงเก็บไฟล์ขาเข้าไว้",
    "nvidia_upscale_omitted_native": "{name}: เป้าหมายที่ขอไม่ทำให้วิดีโอ {width}x{height} ใหญ่ขึ้น จึงปรับภาพต่อที่ความละเอียดเดิมโดยไม่อัปสเกล",
    "upscale_skipped_vfr": "{name}: ข้ามเพราะจังหวะเฟรมน่าจะเป็นอัตราเฟรมแปรผัน จึงเก็บไฟล์ขาเข้าไว้",
    "upscale_skipped_hdr": "{name}: ข้ามเพราะเส้นทาง NVIDIA รุ่นแรกยอมรับเฉพาะอินพุต SDR 8-bit จึงเก็บไฟล์ขาเข้าไว้",
    "upscale_skipped_rotation": "{name}: ข้ามเพราะใช้ข้อมูลเมตาการหมุนหรือเมทริกซ์การแสดงผล จึงเก็บไฟล์ขาเข้าไว้",
    "upscale_skipped_sar": "{name}: ข้ามเพราะใช้พิกเซลที่ไม่เป็นสี่เหลี่ยมจัตุรัส ({sar}) จึงเก็บไฟล์ขาเข้าไว้",
    "upscale_mux_warning": "{name}: ประมวลผล NVIDIA เสร็จพร้อมคำเตือนเกี่ยวกับการเก็บสตรีม: {details}",
    "stop_button": "หยุดชุดปัจจุบัน",
    "stopping_button": "กำลังหยุด…",
    "cancel_requested": "ส่งคำขอหยุดแล้ว การทำงานปัจจุบันจะหยุดที่จุดปลอดภัยถัดไป",
    "batch_cancelled": "ผู้ใช้หยุดชุดงานแล้ว เก็บผลลัพธ์ที่เสร็จและไฟล์ขาเข้าทั้งหมดไว้",
    "recovery_heading": "### กู้คืนชุดงานที่ถูกขัดจังหวะ",
    "recovery_help": "ชุดงานก่อนหน้ามีงานที่ยังไม่เสร็จ การทำต่อเป็นแบบสั่งเอง: ระบบจะตรวจสอบไฟล์ที่เสร็จแล้วอีกครั้ง และทำซ้ำเฉพาะขั้นตอนที่ค้างหรือถูกขัดจังหวะ",
    "recovery_setting_on": "เปิด",
    "recovery_setting_off": "ปิด",
    "recovery_settings_summary": "**การตั้งค่าที่กู้คืน (ตรึงไว้สำหรับการทำต่อครั้งนี้):** ค้าง {pending}/{total}; ลายน้ำ={watermark}; เอนจิน={cleaner}; ผลลัพธ์={output_quality}; มาสก์={mask}; Denoise={denoise}; Deblur={deblur}; อัปสเกล={upscale}; โมเดลอัปสเกล={upscale_quality}; ตัวแปลงสัญญาณ={codec}; ไฟล์มาสเตอร์สะอาด={clean_master}",
    "recovery_requirements_summary": "**ต้องยอมรับใหม่สำหรับการทำต่อครั้งนี้:** {requirements} การยืนยันเหล่านี้มีผลเฉพาะการทำงานครั้งนี้และไม่เปลี่ยนการตั้งค่าที่กู้คืน",
    "recovery_requirement_noncommercial": "ข้อกำหนดโมเดลแบบไม่ใช่เชิงพาณิชย์",
    "recovery_requirement_nvidia": "ข้อกำหนด NVIDIA VFX",
    "recovery_requirement_unresolved": "คำเตือนสิทธิ์การใช้งานที่ยังไม่มีข้อสรุป",
    "recovery_requirements_none": "ไม่มี",
    "recovery_details_failed": "อ่านการตั้งค่าของชุดงานที่เลือกไม่ได้: {error}",
    "recovery_select_label": "ชุดงานที่กู้คืนได้",
    "recovery_choice": "{batch_id} · อัปเดต {updated_at} · ค้าง {pending}/{total}",
    "recovery_resume_button": "ทำชุดงานที่เลือกต่อ",
    "recovery_dismiss_button": "ละทิ้งการแจ้งเตือน",
    "recovery_none": "ไม่มีชุดงานที่กู้คืนได้เหลืออยู่",
    "recovery_resume_ready": "กำลังทำวิดีโอ {total} ไฟล์ต่อใน {folder} ตรวจสอบไฟล์ที่เสร็จแล้วอีกครั้ง และจะทำเฉพาะงานที่ยังไม่เสร็จ",
    "recovery_validation_progress": "กำลังตรวจสอบผลลัพธ์ที่เสร็จแล้ว: {completed}/{total}",
    "recovery_already_active": "มีการกู้คืนอื่นกำลังทำงานอยู่",
    "recovery_more_failures": "+อีก {count} รายการ; ดู batch_state.json",
    "recovery_resume_failed": "ทำชุดงานต่อไม่ได้: {error}",
    "recovery_source_changed": "{name}: ไฟล์ต้นฉบับหายไปหรือเปลี่ยนแปลง โปรดคืนไฟล์เดิมก่อนทำรายการนี้ต่อ",
    "recovery_dismissed": "ละทิ้งรายการกู้คืนแล้ว ไม่มีการลบไฟล์ที่มีอยู่",
}

if set(_THAI) != set(ENGLISH):
    raise RuntimeError(
        "Thai translation table does not match English: "
        f"missing={sorted(set(ENGLISH) - set(_THAI))}, "
        f"extra={sorted(set(_THAI) - set(ENGLISH))}"
    )
TRANSLATIONS["th-TH"] = _THAI

_VIETNAMESE = {
    "language_label": "Ngôn ngữ",
    "header": "# 🎬 FrameMend Portable\n### Trình xóa hình mờ Sora cho Windows — xóa hình mờ, giảm nhiễu hoặc mờ, nâng độ phân giải hay kết hợp các bước cho một video hoặc cả lô\n\nTính năng xóa hình mờ được bật mặc định và lưu `<original-name>_clean`. Các điều khiển NVIDIA độc lập có thể làm sạch ở độ phân giải nguồn, nâng độ phân giải hoặc thực hiện cả hai, dù có hay không xóa hình mờ. Mỗi kết quả hoàn tất sẽ xuất hiện ngay trong thư mục đầu ra được liệt kê.",
    "runtime": "**Tăng tốc:** {device} | YOLO {detector_precision}, lô {detector_batch} | Công cụ đã chọn: {backend} | {encoder}",
    "backend_lama_ready": "LaMa FP32, lô {batch}",
    "backend_e2fgvi_ready": "E2FGVI-HQ {precision}",
    "backend_e2fgvi_unavailable": "E2FGVI-HQ không khả dụng (cần CUDA)",
    "backend_propainter_ready": "ProPainter khả dụng (CUDA; tải mô hình khi cần)",
    "backend_propainter_unavailable": "ProPainter không khả dụng (cần CUDA)",
    "backend_diffueraser_ready": "DiffuEraser khả dụng (thử nghiệm; tải khi cần; rất chậm)",
    "backend_diffueraser_unavailable": "DiffuEraser không khả dụng (cần CUDA)",
    "cuda_required_error": "{backend} cần GPU NVIDIA có CUDA. Chọn LaMa để dùng phương án CPU chậm hơn.",
    "cleaning_mode_label": "Chế độ làm sạch",
    "cleaning_mode_info": "LaMa nhanh nhất và có phương án CPU chậm hơn. E2FGVI-HQ cần GPU NVIDIA CUDA và dùng các khung hình lân cận để giảm nhấp nháy. ProPainter là lựa chọn xử lý theo thời gian chất lượng cao. DiffuEraser đang ở mức thử nghiệm và rất chậm. Các mô hình lớn được tải khi cần. E2FGVI-HQ, ProPainter và mô hình tiên nghiệm ProPainter của DiffuEraser chỉ dành cho mục đích phi thương mại.",
    "mode_lama": "Nhanh — LaMa",
    "mode_e2fgvi": "Chất lượng theo thời gian — E2FGVI-HQ (cần CUDA, chậm hơn)",
    "mode_propainter": "Chất lượng cao — ProPainter (CUDA; mô hình tải khi cần)",
    "mode_diffueraser": "Thử nghiệm — DiffuEraser (CUDA; tải khi cần; rất chậm)",
    "nvidia_denoise_enabled_label": "Khử nhiễu bằng NVIDIA",
    "nvidia_denoise_enabled_info": "Tùy chọn giảm nhiễu và hiện tượng nén ở cùng độ phân giải. Bước này chạy trước Deblur và nâng độ phân giải khi các bước đó được bật.",
    "nvidia_denoise_strength_label": "Mức khử nhiễu",
    "nvidia_denoise_strength_info": "Mức Thấp là mặc định được khuyên dùng. Mức mạnh hơn có thể làm mềm hạt phim có chủ ý và chi tiết mịn.",
    "nvidia_deblur_enabled_label": "Khử mờ bằng NVIDIA",
    "nvidia_deblur_enabled_info": "Tùy chọn phục hồi độ nét cạnh ở cùng độ phân giải. Bước này chạy sau Denoise và trước khi nâng độ phân giải nếu các bước đó được bật.",
    "nvidia_deblur_strength_label": "Mức khử mờ",
    "nvidia_deblur_strength_info": "Mức Thấp là mặc định được khuyên dùng. Mức mạnh hơn có thể tạo quầng sáng hoặc viền rung trên nội dung đã nén.",
    "nvidia_cleanup_chain_warning": "Cảnh báo — chuỗi làm sạch nâng cao: Denoise chạy trước, tiếp theo là Deblur rồi mới đến bước nâng độ phân giải tùy chọn. Dùng cả hai hiệu ứng làm sạch có thể xử lý quá mức chi tiết mịn; hãy bắt đầu với mức Thấp cho từng hiệu ứng.",
    "technical_license_warning": "### Cảnh báo kỹ thuật về giấy phép\nBản kiểm tra thành phần này là tài liệu kỹ thuật, không phải tư vấn pháp lý. Một số mục về bộ dò và mô hình vẫn chưa được giải quyết. Việc xác nhận cảnh báo chỉ ghi nhận rằng bạn đã biết; không cấp phép, không giải quyết giấy phép và không cho phép bất kỳ cách sử dụng nào.",
    "unresolved_license_accept_label": "Tôi hiểu rằng giấy phép của một số bộ dò và mô hình vẫn chưa được giải quyết",
    "unresolved_license_accept_info": "Nội dung này bao gồm trọng số bộ dò hiện tại và các vấn đề nguồn gốc đã ghi nhận của LaMa, PCM và SPyNet khi áp dụng. Hãy xem THIRD_PARTY_COMPONENTS.json và THIRD_PARTY_NOTICES.md. Đánh dấu ô này không phải là sự cho phép hay xác nhận pháp lý.",
    "pipeline_complete": "Xử lý hoàn tất. Đầu ra: {outputs}",
    "pipeline_partial": "Xử lý hoàn tất một phần. Đầu ra: {outputs}; thất bại: {failed}. {details}",
    "pipeline_cancelled": "Đã dừng xử lý. Các đầu ra hoàn tất được giữ lại: {outputs}",
    "pipeline_setup_failed": "Không thể bắt đầu xử lý: {error}",
    "encoder_lossless": "Bản chính FFV1 không mất dữ liệu (CPU)",
    "output_quality_label": "Chất lượng đầu ra",
    "output_quality_info": "Chất lượng cao là mặc định. Video không phát hiện hình mờ được giữ nguyên mà không mã hóa lại. Bản chính không mất dữ liệu lưu các khung hình đã chỉnh sửa dưới dạng FFV1/MKV và có thể rất lớn. Không cấu hình nào tự nâng độ phân giải.",
    "quality_balanced": "Cân bằng — nhỏ hơn và nhanh hơn (có mất dữ liệu)",
    "quality_source_faithful": "Chất lượng cao — khuyên dùng (vẫn có mất dữ liệu)",
    "quality_lossless_master": "Bản chính không mất dữ liệu — FFV1/MKV (rất lớn)",
    "select_heading": "### 📤 Chọn video",
    "select_help": "Dùng **Duyệt và thêm video** để mở hộp chọn nhiều tệp của Windows (Ctrl/Shift để chọn nhiều tệp), bấm lại để thêm tệp hoặc kéo nhiều video vào danh sách.",
    "browse_button": "📁 Duyệt và thêm video",
    "selected_videos_label": "Video đã chọn",
    "process_button": "🚀 Xử lý các video đã chọn",
    "status_label": "Trạng thái xử lý",
    "output_folder_label": "Thư mục đầu ra",
    "completed_outputs_label": "Video đã hoàn tất — có thể dùng ngay",
    "instructions": "---\n### 📝 Cách hoạt động\n1. Chọn một hoặc nhiều video MP4, MOV, AVI hoặc MKV\n2. Giữ **Xóa hình mờ** bật (mặc định) để xóa hình mờ Sora, hoặc tắt để chỉ xử lý bằng NVIDIA\n3. Khi xóa hình mờ, hãy chọn công cụ, phạm vi mặt nạ và chất lượng đầu ra\n4. Bật độc lập khử nhiễu, khử mờ, nâng độ phân giải bằng NVIDIA hoặc kết hợp các bước\n5. Chỉ khởi động hàng đợi một lần; video được xử lý lần lượt để GPU ổn định\n6. Kết quả xuất hiện ngay với hậu tố bước ngắn gọn `*_clean`, `*_dn`, `*_db` và `*_up`; chuỗi đầy đủ dài nhất là `*_clean_dn_db_up`. Kết quả vẫn nằm trong thư mục đầu ra được liệt kê\n\n**Không có bước ZIP:** kết quả được giữ dưới dạng các tệp video riêng lẻ.",
    "footer": "---\nDự án SoraWatermarkCleaner gốc của [linkedlist771](https://github.com/linkedlist771) · FrameMend Portable do **Andrei Pemberton** duy trì và phát hành ([@andreipemberton](https://github.com/andreipemberton)) · Cộng tác viên lập trình AI: **Coda Lilitari** (GitHub: [CodaLilitari](https://github.com/CodaLilitari)) · [Kho mã FrameMend Portable](https://github.com/CodaLilitari/framemend-portable)\n\nFork cộng đồng độc lập; không liên kết với và không được linkedlist771, OpenAI hoặc NVIDIA chứng thực.",
    "phase_detect": "🔍 Đang phát hiện hình mờ",
    "phase_remove": "🧹 Đang xóa hình mờ",
    "phase_audio": "🎵 Đang giữ âm thanh và siêu dữ liệu",
    "progress_start": "🚀 Bắt đầu video {index}/{total}: {name}",
    "progress_complete": "✅ Hàng đợi hoàn tất",
    "no_videos": "⚠️ Trước tiên hãy chọn ít nhất một video.",
    "queue_start_failed": "❌ Không thể bắt đầu hàng đợi xử lý: {error}",
    "queue_ready": "⏳ Đã xếp hàng {total} video. Các tệp hoàn tất sẽ lần lượt xuất hiện bên dưới.\n📂 Thư mục đầu ra: {folder}",
    "item_complete": "✅ Hoàn tất {index}/{total}: {output}\nĐã hoàn tất {completed}; thất bại {failed}.",
    "item_audio_warning": "⚠️ Hoàn tất {index}/{total}: {output} (video đã sạch nhưng ghép âm thanh thất bại).\nĐã hoàn tất {completed}; thất bại {failed}.",
    "item_failed": "❌ Thất bại {index}/{total}: {name}: {error}\nĐã hoàn tất {completed}; thất bại {failed}. Đang tiếp tục hàng đợi.",
    "batch_summary": "✅ Đã hoàn tất {completed}/{total} video.",
    "batch_failures": "❌ Thất bại {count}: {details}",
    "batch_warnings": "⚠️ Cảnh báo: {details}",
    "audio_warning_detail": "{name}: ghép âm thanh thất bại",
    "single_missing": "⚠️ Trước tiên hãy chọn một video.",
    "single_success": "✅ Đã lưu: {output}",
    "single_audio_warning": "⚠️ Hình mờ đã được xóa nhưng ghép âm thanh thất bại. Kết quả video sạch không có âm thanh có tại {output}.",
    "single_failed": "❌ Lỗi khi xử lý video: {error}",
    "noncommercial_accept_label": "Tôi hiểu rằng E2FGVI-HQ, ProPainter và mô hình tiên nghiệm ProPainter của DiffuEraser chỉ dành cho mục đích phi thương mại",
    "noncommercial_accept_info": "Chỉ bắt buộc khi chuẩn bị ProPainter hoặc DiffuEraser. Các gói mô hình đã xác minh được tải khi cần.",
    "noncommercial_accept_error": "Hãy xem xét và chấp nhận điều khoản mô hình phi thương mại trước khi chuẩn bị {backend}.",
    "model_setup_progress": "Đang chuẩn bị {backend}: {artifact} ({percent}%)",
    "mask_coverage_label": "Phạm vi mặt nạ",
    "mask_coverage_info": "Kiểm soát cách hộp hình mờ được ổn định giữa các khung hình và mở rộng trước khi tái tạo. Khuyên dùng mức Tiêu chuẩn. Mức Rộng hơn bắt các cạnh khó xử lý tốt hơn nhưng tái tạo nhiều ảnh nguồn hơn.",
    "mask_coverage_conservative": "Thận trọng — giữ lại nhiều ảnh nguồn hơn",
    "mask_coverage_standard": "Tiêu chuẩn — khuyên dùng",
    "mask_coverage_wider": "Rộng hơn — phủ cạnh mạnh hơn",
    "watermark_removal_label": "Xóa hình mờ",
    "watermark_removal_info": "Được bật mặc định để xóa hình mờ Sora. Tắt tùy chọn này để chỉ làm sạch, nâng độ phân giải bằng NVIDIA hoặc thực hiện cả hai. Tệp nguồn không bao giờ bị ghi đè.",
    "processing_action_required": "Hãy bật xóa hình mờ, làm sạch NVIDIA hoặc nâng độ phân giải NVIDIA.",
    "runtime_upscale_only": "**Tăng tốc:** {device} | Xóa hình mờ: tắt | Chỉ xử lý bằng NVIDIA",
    "runtime_no_processing": "**Tăng tốc:** {device} | Xóa hình mờ: tắt | Xử lý NVIDIA: tắt — hãy chọn ít nhất một tác vụ",
    "postprocess_label": "Hậu xử lý tùy chọn",
    "postprocess_info": "Bước làm sạch NVIDIA tùy chọn chạy ở độ phân giải nguồn; bước nâng độ phân giải tùy chọn chạy sau và giữ nguyên tỷ lệ khung hình. Khi bật xóa hình mờ và **Giữ bản chính đã xóa hình mờ**, bản chính `*_clean` ở độ phân giải gốc vẫn có sẵn. Lần dùng đầu sẽ tải môi trường NVIDIA VFX đã cố định sau khi bạn chấp nhận các điều khoản riêng của NVIDIA.",
    "postprocess_none": "Không — không xử lý bằng NVIDIA",
    "postprocess_nvidia": "Làm sạch và/hoặc nâng độ phân giải video bằng NVIDIA (CUDA)",
    "nvidia_cleanup_label": "Làm sạch NVIDIA",
    "nvidia_cleanup_info": "Xử lý tùy chọn ở cùng độ phân giải trước khi nâng độ phân giải. Denoise giảm nhiễu nén; Deblur khôi phục độ nét cạnh.",
    "nvidia_strength_label": "Mức làm sạch",
    "nvidia_strength_info": "Điều khiển hiệu ứng làm sạch cùng độ phân giải đã chọn. Mức Thấp là mặc định được khuyên dùng.",
    "nvidia_upscale_label": "Nâng độ phân giải bằng NVIDIA",
    "nvidia_upscale_info": "Tùy chọn phóng lớn video sau khi làm sạch và vẫn giữ tỷ lệ khung hình. Không lưu tệp trung gian của bước làm sạch.",
    "preserve_clean_master_label": "Giữ bản chính đã xóa hình mờ",
    "preserve_clean_master_info": "Được bật mặc định. Giữ cả kết quả gốc `*_clean` và bản dẫn xuất NVIDIA. Nếu tắt, chỉ xóa tệp sạch đã tạo sau khi bản dẫn xuất được xác minh và một lần xác minh mạnh mới xác nhận tệp `*_clean` không thay đổi. Không bao giờ xóa tệp do người dùng thay thế hoặc chỉnh sửa; khi lỗi, hủy hoặc NVIDIA gặp lỗi thiết lập nghiêm trọng, tệp dự phòng đã xác minh được giữ, hiển thị và vẫn có thể phục hồi.",
    "nvidia_target_label": "Mục tiêu nâng độ phân giải NVIDIA",
    "nvidia_target_info": "Chọn khung giới hạn FHD, QHD hoặc UHD giữ nguyên tỷ lệ, hoặc một hệ số phóng cụ thể. NVIDIA VFX hỗ trợ tối đa 4x.",
    "nvidia_target_fhd": "FHD — vừa trong 1920×1080",
    "nvidia_target_qhd": "QHD — vừa trong 2560×1440",
    "nvidia_target_uhd": "UHD — vừa trong 3840×2160 (mặc định)",
    "nvidia_target_scale_1_5x": "1.5x",
    "nvidia_target_scale_2x": "2x",
    "nvidia_target_scale_3x": "3x",
    "nvidia_target_scale_4x": "4x (tối đa)",
    "nvidia_quality_label": "Chất lượng NVIDIA",
    "nvidia_quality_info": "Standard High là mặc định được khuyên dùng cho video nguồn thông thường. Standard Ultra cho chất lượng cao nhất trong chế độ standard. Clean-source High và Ultra là các chế độ riêng cho nguồn đã sạch, có bitrate cao.",
    "nvidia_quality_standard_high": "Standard High — khuyên dùng",
    "nvidia_quality_standard_ultra": "Standard Ultra — chất lượng standard tối đa",
    "nvidia_quality_clean_high": "Clean High — khuyên dùng",
    "nvidia_quality_clean_ultra": "Clean Ultra — chi tiết tối đa",
    "nvidia_quality_compressed": "Compressed — giảm hiện tượng nén",
    "nvidia_cleanup_off": "Tắt — không làm sạch",
    "nvidia_cleanup_denoise": "Denoise — giảm nhiễu nén",
    "nvidia_cleanup_deblur": "Deblur — khôi phục độ nét cạnh",
    "nvidia_strength_low": "Thấp",
    "nvidia_strength_medium": "Trung bình",
    "nvidia_strength_high": "Cao",
    "nvidia_strength_ultra": "Ultra",
    "nvidia_codec_auto": "Tự động — H.264 đến 4K; HEVC trên 4K",
    "nvidia_codec_h264": "H.264 — tương thích rộng",
    "nvidia_codec_hevc": "HEVC — độ phân giải cao hơn",
    "nvidia_codec_label": "Codec đầu ra NVIDIA",
    "nvidia_codec_info": "Chế độ Tự động dùng H.264 khi cả hai kích thước đầu ra không vượt quá 4096 pixel và dùng HEVC khi một trong hai kích thước vượt quá 4096.",
    "nvidia_terms_accept_label": "Tôi chấp nhận NVIDIA Software License Agreement, AI Product Terms và Open Model License cho lượt tải tùy chọn này",
    "nvidia_terms_accept_info": "Bắt buộc trước lần sử dụng đầu tiên. Wheel NVIDIA VFX 0.1.0.1 đã cố định (tải khoảng 468 MiB; cài đặt khoảng 793 MiB) chỉ được lưu trong user_data và không nằm trong bất kỳ ZIP portable nào. Hãy xem [NVIDIA Software License Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/), [AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/) và [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).",
    "nvidia_terms_accept_error": "Hãy chấp nhận các điều khoản riêng của NVIDIA trước khi cài đặt hoặc dùng tính năng làm sạch hay nâng độ phân giải NVIDIA.",
    "runtime_postprocess": " | Hậu xử lý: {postprocess}",
    "postprocess_none_status": "không",
    "postprocess_nvidia_ready": "Xử lý video NVIDIA đã sẵn sàng",
    "postprocess_nvidia_first_use": "Xử lý video NVIDIA cần tải môi trường cho lần dùng đầu",
    "postprocess_nvidia_unavailable": "Xử lý video NVIDIA không khả dụng (cần Windows x64, CPython 3.13.15 portable và NVIDIA CUDA)",
    "phase_release_cleaner": "Đang giải phóng các mô hình xóa hình mờ",
    "phase_prepare_upscaler": "Đang chuẩn bị xử lý video NVIDIA",
    "phase_upscale": "Đang xử lý bằng NVIDIA Video Effects",
    "upscale_phase_start": "Bắt đầu xử lý NVIDIA cho {total} video đủ điều kiện. Mọi tệp đầu vào vẫn giữ nguyên.",
    "upscale_only_phase_start": "Xóa hình mờ đang tắt. Bắt đầu xử lý NVIDIA cho {total} video nguồn đủ điều kiện. Các tệp gốc vẫn giữ nguyên.",
    "item_upscale_complete": "Xử lý NVIDIA hoàn tất {index}/{total}: {output}. Tệp đầu vào được giữ lại.",
    "item_upscale_failed": "Xử lý NVIDIA thất bại {index}/{total}: {name}: {error}. Tệp đầu vào được giữ lại.",
    "upscale_setup_failed": "Không thể bắt đầu xử lý video NVIDIA: {error}. Mọi tệp đầu vào vẫn giữ nguyên.",
    "batch_upscale_summary": "Xử lý NVIDIA đã tạo {completed}/{total} bản dẫn xuất đủ điều kiện.",
    "batch_upscale_failures": "Xử lý NVIDIA thất bại {count}: {details}",
    "upscale_skipped_resolution": "{name}: bỏ qua ở {width}x{height}; mục tiêu đã chọn không thể phóng lớn mà không thu nhỏ trước; tệp đầu vào được giữ lại",
    "nvidia_upscale_omitted_native": "{name}: mục tiêu yêu cầu không làm video {width}x{height} lớn hơn; tiếp tục làm sạch ở độ phân giải gốc mà không nâng độ phân giải",
    "upscale_skipped_vfr": "{name}: bỏ qua vì nhịp khung hình có vẻ biến đổi; tệp đầu vào được giữ lại",
    "upscale_skipped_hdr": "{name}: bỏ qua vì đường xử lý NVIDIA ban đầu chỉ nhận đầu vào SDR 8-bit; tệp đầu vào được giữ lại",
    "upscale_skipped_rotation": "{name}: bỏ qua vì video dùng siêu dữ liệu xoay/ma trận hiển thị; tệp đầu vào được giữ lại",
    "upscale_skipped_sar": "{name}: bỏ qua vì video dùng pixel không vuông ({sar}); tệp đầu vào được giữ lại",
    "upscale_mux_warning": "{name}: xử lý NVIDIA hoàn tất nhưng có cảnh báo khi giữ luồng: {details}",
    "stop_button": "Dừng lô hiện tại",
    "stopping_button": "Đang dừng…",
    "cancel_requested": "Đã yêu cầu dừng. Tác vụ hiện tại sẽ dừng tại điểm an toàn tiếp theo.",
    "batch_cancelled": "Người dùng đã dừng lô; các đầu ra hoàn tất và tệp đầu vào được giữ lại.",
    "recovery_heading": "### Phục hồi lô bị gián đoạn",
    "recovery_help": "Một lô trước còn công việc chưa hoàn tất. Việc tiếp tục luôn do người dùng khởi động: các tệp đã hoàn tất được xác minh lại và chỉ các bước đang chờ hoặc bị gián đoạn mới được thử lại.",
    "recovery_setting_on": "Bật",
    "recovery_setting_off": "Tắt",
    "recovery_settings_summary": "**Cài đặt đã khôi phục (cố định cho lần tiếp tục này):** còn {pending}/{total} mục; hình mờ={watermark}; công cụ={cleaner}; đầu ra={output_quality}; mặt nạ={mask}; khử nhiễu={denoise}; khử mờ={deblur}; nâng độ phân giải={upscale}; mô hình nâng độ phân giải={upscale_quality}; codec={codec}; bản chính sạch={clean_master}.",
    "recovery_requirements_summary": "**Cần chấp nhận lại cho lần tiếp tục này:** {requirements}. Các xác nhận này chỉ áp dụng rõ ràng cho lượt chạy này và không thay đổi cài đặt xử lý đã khôi phục.",
    "recovery_requirement_noncommercial": "điều khoản mô hình phi thương mại",
    "recovery_requirement_nvidia": "điều khoản NVIDIA VFX",
    "recovery_requirement_unresolved": "cảnh báo giấy phép chưa được giải quyết",
    "recovery_requirements_none": "không có",
    "recovery_details_failed": "Không thể đọc cài đặt của lô đã chọn: {error}",
    "recovery_select_label": "Lô có thể phục hồi",
    "recovery_choice": "{batch_id} · cập nhật {updated_at} · còn {pending}/{total}",
    "recovery_resume_button": "Tiếp tục lô đã chọn",
    "recovery_dismiss_button": "Bỏ qua",
    "recovery_none": "Không còn lô nào có thể phục hồi.",
    "recovery_resume_ready": "Đang tiếp tục {total} video trong {folder}. Các tệp đã hoàn tất được xác minh lại; chỉ công việc chưa hoàn tất mới chạy.",
    "recovery_validation_progress": "Đang xác minh đầu ra đã hoàn tất: {completed}/{total}",
    "recovery_already_active": "một lượt phục hồi khác đang hoạt động",
    "recovery_more_failures": "+{count} mục khác; xem batch_state.json",
    "recovery_resume_failed": "Không thể tiếp tục lô: {error}",
    "recovery_source_changed": "{name}: tệp nguồn bị thiếu hoặc đã thay đổi; hãy khôi phục tệp gốc trước khi tiếp tục mục này",
    "recovery_dismissed": "Đã bỏ qua hồ sơ phục hồi. Không tệp hiện có nào bị xóa.",
}

if set(_VIETNAMESE) != set(ENGLISH):
    raise RuntimeError(
        "Vietnamese translation table does not match English: "
        f"missing={sorted(set(ENGLISH) - set(_VIETNAMESE))}, "
        f"extra={sorted(set(_VIETNAMESE) - set(ENGLISH))}"
    )
TRANSLATIONS["vi-VN"] = _VIETNAMESE

# Unblend appears in the interface only when a mark profile is installed.
_UNBLEND_TRANSLATIONS = {
    "en": {
        "mode_unblend": (
            "Precise — Unblend (reverses your own measured mark; no repainting)"
        ),
        "backend_unblend_ready": "Unblend (your own measured mark)",
        "backend_unblend_unavailable": (
            "Unblend unavailable (no mark profile installed)"
        ),
        "cleaning_mode_info_unblend": (
            "Unblend computes the original picture back under your own "
            "measured mark and refuses clips that carry another account's "
            "mark."
        ),
        "runtime_without_detector": (
            "**Acceleration:** {device} | Selected backend: {backend} | {encoder}"
        ),
    },
    "ru": {
        "mode_unblend": (
            "Точное восстановление — Unblend (только ваш измеренный знак, "
            "без дорисовки)"
        ),
        "backend_unblend_ready": "Unblend (ваш измеренный знак)",
        "backend_unblend_unavailable": (
            "Unblend недоступен (профиль знака не установлен)"
        ),
        "cleaning_mode_info_unblend": (
            "Unblend вычисляет исходное изображение под вашим собственным "
            "измеренным знаком и отклоняет ролики со знаком другого "
            "аккаунта."
        ),
        "runtime_without_detector": (
            "**Ускорение:** {device} | Выбранный модуль: {backend} | {encoder}"
        ),
    },
    "uk": {
        "mode_unblend": (
            "Точне відновлення — Unblend (лише ваш виміряний знак, без "
            "домальовування)"
        ),
        "backend_unblend_ready": "Unblend (ваш виміряний знак)",
        "backend_unblend_unavailable": (
            "Unblend недоступний (профіль знака не встановлено)"
        ),
        "cleaning_mode_info_unblend": (
            "Unblend обчислює початкове зображення під вашим власним "
            "виміряним знаком і відхиляє ролики зі знаком іншого "
            "облікового запису."
        ),
        "runtime_without_detector": (
            "**Прискорення:** {device} | Вибраний модуль: {backend} | {encoder}"
        ),
    },
    "de": {
        "mode_unblend": (
            "Präzise — Unblend (nur Ihr eigenes vermessenes Zeichen, ohne "
            "Übermalen)"
        ),
        "backend_unblend_ready": "Unblend (Ihr eigenes vermessenes Zeichen)",
        "backend_unblend_unavailable": (
            "Unblend nicht verfügbar (kein Zeichenprofil installiert)"
        ),
        "cleaning_mode_info_unblend": (
            "Unblend berechnet das ursprüngliche Bild unter Ihrem eigenen "
            "vermessenen Wasserzeichen zurück und lehnt Clips mit dem "
            "Zeichen eines anderen Kontos ab."
        ),
        "runtime_without_detector": (
            "**Beschleunigung:** {device} | Gewähltes Modul: {backend} | "
            "{encoder}"
        ),
    },
    "cho": {
        "mode_unblend": "Precise — Unblend (chi̱ watermark illa)",
        "backend_unblend_ready": "Unblend (chi̱ watermark illa)",
        "backend_unblend_unavailable": (
            "Unblend unavailable (watermark profile yʋt iksho)"
        ),
        "cleaning_mode_info_unblend": (
            "Unblend yʋt chi̱ watermark illa a̱ kashuffi. Account inla i̱ "
            "watermark a̱ kashuffi kiyo."
        ),
        "runtime_without_detector": (
            "**Pʋlhki:** {device} | Backend atokolit: {backend} | {encoder}"
        ),
    },
    "zh-Hans": {
        "mode_unblend": "精确还原 — Unblend（仅限你自己的已测量水印；不重绘画面）",
        "backend_unblend_ready": "Unblend（你自己的已测量水印）",
        "backend_unblend_unavailable": "Unblend 不可用（未安装水印配置文件）",
        "cleaning_mode_info_unblend": (
            "Unblend 通过计算还原你自己的已测量水印下方的原始画面，并拒绝处理带有其他账号水印的视频。"
        ),
        "runtime_without_detector": (
            "**加速：** {device} | 已选后端：{backend} | {encoder}"
        ),
    },
    "zh-Hant": {
        "mode_unblend": "精確還原 — Unblend（僅限你自己的已測量水印；不重繪畫面）",
        "backend_unblend_ready": "Unblend（你自己的已測量水印）",
        "backend_unblend_unavailable": "Unblend 不可用（未安裝水印設定檔）",
        "cleaning_mode_info_unblend": (
            "Unblend 透過計算還原你自己的已測量水印下方的原始畫面，並拒絕處理帶有其他帳號水印的影片。"
        ),
        "runtime_without_detector": (
            "**加速：** {device} | 已選後端：{backend} | {encoder}"
        ),
    },
    "ja-JP": {
        "mode_unblend": "正確な復元 — Unblend（測定済みの自分の透かし専用、描き直しなし）",
        "backend_unblend_ready": "Unblend（測定済みの自分の透かし）",
        "backend_unblend_unavailable": "Unblendは使用できません（透かしプロファイルが未インストール）",
        "cleaning_mode_info_unblend": (
            "Unblendは、測定済みの自分の透かしの下にある元の映像を計算で復元し、他のアカウントの透かしが入った動画は処理しません。"
        ),
        "runtime_without_detector": (
            "**アクセラレーション:** {device} | 選択中のバックエンド: {backend} | {encoder}"
        ),
    },
    "ko-KR": {
        "mode_unblend": "정확한 복원 — Unblend(측정된 본인 워터마크 전용, 다시 그리지 않음)",
        "backend_unblend_ready": "Unblend(측정된 본인 워터마크)",
        "backend_unblend_unavailable": "Unblend 사용 불가(워터마크 프로필이 설치되지 않음)",
        "cleaning_mode_info_unblend": (
            "Unblend는 측정된 본인 워터마크 아래의 원래 영상을 계산으로 복원하며, 다른 계정의 워터마크가 있는 "
            "영상은 처리하지 않습니다."
        ),
        "runtime_without_detector": (
            "**가속:** {device} | 선택한 백엔드: {backend} | {encoder}"
        ),
    },
    "es-419": {
        "mode_unblend": (
            "Preciso — Unblend (solo tu propia marca medida; sin repintar)"
        ),
        "backend_unblend_ready": "Unblend (tu propia marca medida)",
        "backend_unblend_unavailable": (
            "Unblend no disponible (no hay un perfil de marca instalado)"
        ),
        "cleaning_mode_info_unblend": (
            "Unblend calcula la imagen original que hay debajo de tu "
            "propia marca medida y rechaza los videos que llevan la marca "
            "de otra cuenta."
        ),
        "runtime_without_detector": (
            "**Aceleración:** {device} | Motor seleccionado: {backend} | "
            "{encoder}"
        ),
    },
    "pt-BR": {
        "mode_unblend": (
            "Preciso — Unblend (apenas a sua própria marca medida; sem repintar)"
        ),
        "backend_unblend_ready": "Unblend (sua própria marca medida)",
        "backend_unblend_unavailable": (
            "Unblend indisponível (nenhum perfil de marca instalado)"
        ),
        "cleaning_mode_info_unblend": (
            "Unblend calcula a imagem original sob a sua própria marca "
            "medida e recusa vídeos com a marca de outra conta."
        ),
        "runtime_without_detector": (
            "**Aceleração:** {device} | Mecanismo selecionado: {backend} | "
            "{encoder}"
        ),
    },
    "fr-FR": {
        "mode_unblend": (
            "Précis — Unblend (uniquement votre propre filigrane mesuré ; "
            "sans repeindre)"
        ),
        "backend_unblend_ready": "Unblend (votre propre filigrane mesuré)",
        "backend_unblend_unavailable": (
            "Unblend indisponible (aucun profil de filigrane installé)"
        ),
        "cleaning_mode_info_unblend": (
            "Unblend recalcule l’image d’origine sous votre propre "
            "filigrane mesuré et refuse les vidéos portant le filigrane "
            "d’un autre compte."
        ),
        "runtime_without_detector": (
            "**Accélération :** {device} | Moteur sélectionné : {backend} "
            "| {encoder}"
        ),
    },
    "th-TH": {
        "mode_unblend": (
            "กู้คืนตรงตามจริง — Unblend "
            "(เฉพาะลายน้ำของคุณเองที่วัดไว้แล้ว; ไม่วาดภาพใหม่)"
        ),
        "backend_unblend_ready": "Unblend (ลายน้ำของคุณเองที่วัดไว้แล้ว)",
        "backend_unblend_unavailable": (
            "Unblend ใช้งานไม่ได้ (ยังไม่ได้ติดตั้งโปรไฟล์ลายน้ำ)"
        ),
        "cleaning_mode_info_unblend": (
            "Unblend คำนวณภาพต้นฉบับใต้ลายน้ำของคุณเองที่"
            "วัดไว้แล้วกลับคืนมา และจะไม่ประมวลผลวิดีโอที่มีลายน้ำของ"
            "บัญชีอื่น"
        ),
        "runtime_without_detector": (
            "**การเร่งความเร็ว:** {device} | แบ็กเอนด์ที่เลือก: {backend} "
            "| {encoder}"
        ),
    },
    "vi-VN": {
        "mode_unblend": (
            "Chính xác — Unblend (chỉ hình mờ đã đo của chính bạn; không vẽ lại)"
        ),
        "backend_unblend_ready": "Unblend (hình mờ đã đo của chính bạn)",
        "backend_unblend_unavailable": (
            "Unblend không khả dụng (chưa cài hồ sơ hình mờ)"
        ),
        "cleaning_mode_info_unblend": (
            "Unblend tính lại hình ảnh gốc bên dưới hình mờ đã đo của "
            "chính bạn và từ chối video mang hình mờ của tài khoản khác."
        ),
        "runtime_without_detector": (
            "**Tăng tốc:** {device} | Công cụ đã chọn: {backend} | {encoder}"
        ),
    },
}

for _language, _strings in _UNBLEND_TRANSLATIONS.items():
    TRANSLATIONS[_language].update(_strings)

_LANGUAGE_ALIASES = {
    "en-us": "en",
    "en-gb": "en",
    "ru-ru": "ru",
    "uk-ua": "uk",
    "de-de": "de",
    "zh": "zh-Hans",
    "zh-cn": "zh-Hans",
    "zh-sg": "zh-Hans",
    "zh-hans": "zh-Hans",
    "zh-tw": "zh-Hant",
    "zh-hk": "zh-Hant",
    "zh-mo": "zh-Hant",
    "zh-hant": "zh-Hant",
    "ja": "ja-JP",
    "ja-jp": "ja-JP",
    "ko": "ko-KR",
    "ko-kr": "ko-KR",
    "es": "es-419",
    "es-419": "es-419",
    "es-mx": "es-419",
    "es-us": "es-419",
    "pt": "pt-BR",
    "pt-br": "pt-BR",
    "fr": "fr-FR",
    "fr-fr": "fr-FR",
    "th": "th-TH",
    "th-th": "th-TH",
    "vi": "vi-VN",
    "vi-vn": "vi-VN",
}


def normalize_language(language: str | None) -> str:
    """Return a supported locale code, defaulting explicitly to English."""
    if language in TRANSLATIONS:
        return language
    if not isinstance(language, str):
        return DEFAULT_LANGUAGE
    normalized = language.strip().replace("_", "-").casefold()
    return _LANGUAGE_ALIASES.get(normalized, DEFAULT_LANGUAGE)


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
