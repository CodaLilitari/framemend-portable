"""Sora Watermark Cleaner - Gradio App

A web application to remove watermarks from Sora-generated videos.
Built with Gradio framework - Simple and reliable!
"""

import gc
import os
from contextlib import suppress
from datetime import datetime
from pathlib import Path
from typing import Optional
from uuid import uuid4
from zipfile import ZIP_STORED, ZipFile

import gradio as gr
import torch

from sorawm.configs import GRADIO_OUTPUT_DIR
from sorawm.core import AudioMergeError, SoraWM
from sorawm.schemas import CleanerType
from sorawm.utils.devices_utils import (
    get_detection_batch_size,
    get_device,
    get_device_summary,
    get_inpaint_batch_size,
    is_bf16_supported,
)
from sorawm.utils.ffmpeg_utils import is_encoder_usable, nvenc_requested


class VideoProcessor:
    """Handle video processing logic."""

    def __init__(self):
        self.sora_wm: Optional[SoraWM] = None
        self.cleaner_type: CleanerType | None = None

    def get_sora_wm(
        self,
        cleaner_type: CleanerType | str = CleanerType.LAMA,
    ) -> SoraWM:
        """Keep one selected GPU backend loaded and reuse it across the queue."""
        requested_type = CleanerType(cleaner_type)
        if (
            requested_type == CleanerType.E2FGVI_HQ
            and not torch.cuda.is_available()
        ):
            raise RuntimeError(
                "E2FGVI-HQ requires an NVIDIA GPU with CUDA. "
                "Select LaMa to use the slower CPU fallback."
            )
        if self.sora_wm is not None and self.cleaner_type != requested_type:
            close = getattr(self.sora_wm.cleaner, "close", None)
            if callable(close):
                close()
            self.sora_wm = None
            self.cleaner_type = None
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()

        if self.sora_wm is None:
            self.sora_wm = SoraWM(cleaner_type=requested_type)
            self.cleaner_type = requested_type
        return self.sora_wm


# Global processor instance
processor = VideoProcessor()


def _progress_phase(pct: int) -> str:
    if pct < 50:
        return "🔍 Detecting watermarks"
    if pct < 95:
        return "🧹 Removing watermarks"
    return "🎵 Merging audio"


def get_runtime_status() -> str:
    device = get_device()
    detector_precision = "FP16" if device.type == "cuda" else "FP32"
    e2fgvi_status = (
        f"E2FGVI-HQ {'BF16' if is_bf16_supported() else 'FP32'}"
        if device.type == "cuda"
        else "E2FGVI-HQ unavailable (CUDA required)"
    )
    encoder = (
        "NVENC"
        if (
            device.type == "cuda"
            and nvenc_requested()
            and is_encoder_usable("h264_nvenc")
        )
        else "x264"
    )
    return (
        f"**Acceleration:** {get_device_summary(device)} | "
        f"YOLO {detector_precision} batch {get_detection_batch_size(device)} | "
        f"LaMa FP32 batch {get_inpaint_batch_size(device)} | "
        f"{e2fgvi_status} | {encoder}"
    )


def process_video(
    input_video,
    cleaner_type: str = CleanerType.LAMA.value,
    progress=gr.Progress(),
):
    """Process uploaded video and remove watermark.

    Args:
        input_video: Path to uploaded video file
        progress: Gradio progress tracker

    Returns:
        tuple: (output_video_path, status_message)
    """
    if input_video is None:
        return None, "⚠️ Please upload a video first!"

    try:
        # Setup paths
        input_path = Path(input_video)
        output_dir = GRADIO_OUTPUT_DIR
        output_dir.mkdir(exist_ok=True)

        selected_cleaner = CleanerType(cleaner_type)
        output_filename = (
            f"cleaned_{selected_cleaner.value}_{input_path.stem}.mp4"
        )
        output_path = output_dir / output_filename

        # Progress callback
        def update_progress(pct: int):
            progress(pct / 100, desc=f"{_progress_phase(pct)}... {pct}%")

        # Process video
        progress(0, desc="🚀 Starting watermark removal...")
        sora_wm = processor.get_sora_wm(selected_cleaner)
        sora_wm.run(
            input_path, output_path, progress_callback=update_progress
        )

        progress(1.0, desc="✅ Complete!")

        return (
            str(output_path),
            f"✅ Successfully processed! Saved to: {output_filename}",
        )

    except AudioMergeError as exc:
        progress(1.0, desc="⚠️ Cleaned video ready without audio")
        return (
            str(exc.recovery_path),
            "⚠️ The watermark was removed, but the audio merge failed. "
            "Your cleaned video-only result is ready to download.",
        )
    except Exception as e:
        error_msg = f"❌ Error processing video: {str(e)}"
        print(error_msg)
        return None, error_msg


def process_batch_videos(
    input_videos: list[str] | None,
    cleaner_type: str = CleanerType.LAMA.value,
    progress=gr.Progress(),
):
    """Queue multiple videos and return individual files plus one ZIP archive."""
    if not input_videos:
        return [], None, "⚠️ Please select one or more videos first!"

    input_paths = [Path(video) for video in input_videos]
    total_videos = len(input_paths)
    batch_id = f"{datetime.now():%Y%m%d_%H%M%S}_{uuid4().hex[:6]}"
    output_root = GRADIO_OUTPUT_DIR
    batch_dir = output_root / f"batch_{batch_id}"
    archive_path = output_root / f"cleaned_batch_{batch_id}.zip"
    try:
        batch_dir.mkdir(parents=True, exist_ok=True)
        selected_cleaner = CleanerType(cleaner_type)
        sora_wm = processor.get_sora_wm(selected_cleaner)
    except Exception as exc:
        error_message = f"❌ Could not start the batch queue: {exc}"
        print(error_message)
        return [], None, error_message

    completed_paths: list[Path] = []
    failures: list[str] = []
    warnings: list[str] = []

    for video_index, input_path in enumerate(input_paths, start=1):
        safe_stem = input_path.stem[:120].rstrip(" .") or f"video_{video_index:03d}"
        output_path = (
            batch_dir
            / f"cleaned_{selected_cleaner.value}_{video_index:03d}_{safe_stem}.mp4"
        )

        def update_progress(
            pct: int,
            current_index: int = video_index,
            current_name: str = input_path.name,
        ):
            pct = max(0, min(int(pct), 100))
            overall_progress = ((current_index - 1) + pct / 100) / total_videos
            progress(
                overall_progress,
                desc=(
                    f"[{current_index}/{total_videos}] {current_name}: "
                    f"{_progress_phase(pct)}... {pct}%"
                ),
            )

        progress(
            (video_index - 1) / total_videos,
            desc=f"🚀 Starting video {video_index}/{total_videos}: {input_path.name}",
        )

        try:
            sora_wm.run(
                input_path,
                output_path,
                progress_callback=update_progress,
            )
            completed_paths.append(output_path)
        except AudioMergeError as exc:
            completed_paths.append(exc.recovery_path)
            warnings.append(
                f"{input_path.name}: cleaned successfully, but audio merge failed"
            )
        except Exception as exc:
            with suppress(OSError):
                output_path.unlink()
            failures.append(f"{input_path.name}: {exc}")
            print(f"❌ Batch item failed: {input_path.name}: {exc}")

    archive_result = None
    archive_error = None
    if completed_paths:
        try:
            with ZipFile(
                archive_path, "w", compression=ZIP_STORED, allowZip64=True
            ) as zip_file:
                for output_path in completed_paths:
                    zip_file.write(output_path, arcname=output_path.name)
            archive_result = str(archive_path)
        except Exception as exc:
            with suppress(OSError):
                archive_path.unlink()
            archive_error = str(exc)
            print(f"❌ Could not create batch ZIP: {exc}")

    progress(1.0, desc="✅ Batch queue complete!")

    success_count = len(completed_paths)
    status_lines = [
        f"✅ Completed {success_count} of {total_videos} video(s).",
    ]
    if archive_result:
        status_lines.append(f"📦 ZIP ready: {archive_path.name}")
    elif archive_error:
        status_lines.append(
            f"⚠️ Cleaned videos are ready, but ZIP creation failed: {archive_error}"
        )
    if failures:
        status_lines.append(f"❌ Failed {len(failures)}: " + " | ".join(failures))
    if warnings:
        status_lines.append("⚠️ " + " | ".join(warnings))

    return (
        [str(path) for path in completed_paths],
        archive_result,
        "\n".join(status_lines),
    )


# Create Gradio interface
with gr.Blocks(
    title="🎬 Sora Watermark Cleaner",
    theme=gr.themes.Soft(),
) as demo:
    # Header
    gr.Markdown(
        """
        # 🎬 Sora Watermark Cleaner
        ### Remove watermarks from Sora-generated videos with ease
        
        Process one video or select a whole batch and let the processing queue run!
        """
    )
    gr.Markdown(get_runtime_status())
    cleaner_type = gr.Radio(
        choices=[
            ("Fast — LaMa", CleanerType.LAMA.value),
            (
                "Temporal Quality — E2FGVI-HQ (CUDA required, slower)",
                CleanerType.E2FGVI_HQ.value,
            ),
        ],
        value=CleanerType.LAMA.value,
        label="Cleaning mode",
        info=(
            "LaMa is fastest and has a slower CPU fallback. E2FGVI-HQ requires "
            "an NVIDIA CUDA GPU and uses neighboring frames to reduce "
            "flicker and downloads its verified model on first use. "
            "E2FGVI-HQ is CC BY-NC 4.0 (non-commercial use only)."
        ),
    )

    with gr.Tabs():
        with gr.Tab("🎬 One Video"):
            with gr.Row():
                with gr.Column():
                    gr.Markdown("### 📤 Upload Video")
                    input_video = gr.Video(
                        label="Input Video",
                        format="mp4",
                        height=300,
                    )

                    process_btn = gr.Button(
                        "🚀 Remove Watermark",
                        variant="primary",
                        size="lg",
                    )

                    status_text = gr.Textbox(
                        label="Status",
                        interactive=False,
                        lines=2,
                    )

                with gr.Column():
                    gr.Markdown("### ⬇️ Download Result")
                    output_video = gr.Video(
                        label="Cleaned Video",
                        height=300,
                    )

        with gr.Tab("📚 Batch Queue"):
            gr.Markdown(
                """
                Select all the videos you want to process. They run automatically
                one after another while the selected model stays loaded in memory.
                """
            )
            batch_input = gr.File(
                label="Videos to process",
                file_count="multiple",
                file_types=[".mp4", ".mov", ".avi", ".mkv"],
                type="filepath",
                height=260,
            )
            batch_process_btn = gr.Button(
                "🚀 Process All Videos",
                variant="primary",
                size="lg",
            )
            batch_status = gr.Textbox(
                label="Batch Status",
                interactive=False,
                lines=5,
            )
            with gr.Row():
                batch_outputs = gr.Files(
                    label="Individual Cleaned Videos",
                    interactive=False,
                )
                batch_archive = gr.File(
                    label="Download Everything as ZIP",
                    interactive=False,
                )

    # Examples section (optional)
    gr.Markdown(
        """
        ---
        ### 📝 Instructions
        1. Use **One Video** for previewing a single result
        2. Use **Batch Queue** to select many videos in one upload
        3. Click the process button once and leave the queue running
        4. Download individual results or the complete ZIP

        **Supported formats:** MP4, AVI, MOV, MKV  
        **Processing:** One video at a time; the selected model stays loaded on the active device
        """
    )

    # Footer
    gr.Markdown(
        """
        ---
        Original project by [linkedlist771](https://github.com/linkedlist771) ·
        Portable CUDA, batch, and E2FGVI-HQ enhancements by **Lilitari** ·
        [This fork](https://github.com/andreipemberton/SoraWatermarkCleaner)
        """
    )

    # Event handlers
    process_btn.click(
        fn=process_video,
        inputs=[input_video, cleaner_type],
        outputs=[output_video, status_text],
        concurrency_limit=1,
        concurrency_id="gpu-watermark-removal",
    )

    batch_process_btn.click(
        fn=process_batch_videos,
        inputs=[batch_input, cleaner_type],
        outputs=[batch_outputs, batch_archive, batch_status],
        concurrency_limit=1,
        concurrency_id="gpu-watermark-removal",
    )

demo.queue(max_size=4, default_concurrency_limit=1)


if __name__ == "__main__":
    configured_port = os.environ.get("SORAWM_GRADIO_PORT")
    demo.launch(
        server_name=os.environ.get("SORAWM_GRADIO_HOST", "127.0.0.1"),
        server_port=int(configured_port) if configured_port else None,
        share=False,
        show_error=True,
        quiet=False,
        inbrowser=True,
    )
