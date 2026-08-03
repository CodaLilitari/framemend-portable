# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
from pathlib import Path

from sorawm.core import SoraWM
from sorawm.schemas import MaskCoverage

if __name__ == "__main__":
    input_video_path = Path("resources/dog_vs_sam.mp4")
    output_video_path = Path("outputs/sora_watermark_removed.mp4")
    sora_wm = SoraWM()
    sora_wm.run(
        input_video_path,
        output_video_path,
        mask_coverage=MaskCoverage.STANDARD,
    )
