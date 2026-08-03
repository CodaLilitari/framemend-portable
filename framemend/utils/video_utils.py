# Modified from linkedlist771/SoraWatermarkCleaner by the FrameMend Portable fork; see CHANGELOG.md.
from fractions import Fraction
from pathlib import Path

import ffmpeg
import numpy as np

# 初始化ffmpeg路径配置（优先使用本地ffmpeg）
from sorawm.utils.ffmpeg_utils import init_ffmpeg

init_ffmpeg()


class VideoLoader:
    def __init__(self, video_path: Path):
        self.video_path = video_path
        self.get_video_info()

    def get_video_info(self):
        probe = ffmpeg.probe(self.video_path)
        video_info = next(s for s in probe["streams"] if s["codec_type"] == "video")
        width = int(video_info["width"])
        height = int(video_info["height"])
        frame_rate = video_info.get("avg_frame_rate") or video_info["r_frame_rate"]
        if frame_rate == "0/0":
            frame_rate = video_info["r_frame_rate"]
        fps = float(Fraction(frame_rate))
        self.width = width
        self.height = height
        self.fps = fps
        self.frame_rate = frame_rate
        self.video_info = video_info
        frame_count = video_info.get("nb_frames")
        if frame_count and frame_count != "N/A":
            self.total_frames = int(frame_count)
        else:
            # 通过时长计算
            duration = float(video_info.get("duration", probe["format"]["duration"]))
            self.total_frames = round(duration * self.fps)

        original_bitrate = video_info.get("bit_rate", None)
        self.original_bitrate = original_bitrate

    def get_output_color_options(self, rgb_lossless: bool = False) -> dict[str, str]:
        """Return source color/display tags suitable for the output encoder."""
        options: dict[str, str] = {}
        ignored_values = {None, "", "unknown", "unspecified", "reserved", "N/A"}

        if rgb_lossless:
            # BGR24 is full-range RGB; retain source transfer/primaries separately.
            options["color_range"] = "pc"
            options["colorspace"] = "rgb"
        else:
            mappings = {
                "color_range": "color_range",
                "color_space": "colorspace",
                "chroma_location": "chroma_sample_location",
            }
            for source_key, output_key in mappings.items():
                value = self.video_info.get(source_key)
                if value not in ignored_values:
                    options[output_key] = str(value)

        for source_key, output_key in {
            "color_transfer": "color_trc",
            "color_primaries": "color_primaries",
        }.items():
            value = self.video_info.get(source_key)
            if value not in ignored_values:
                options[output_key] = str(value)

        display_aspect_ratio = self.video_info.get("display_aspect_ratio")
        if display_aspect_ratio not in ignored_values | {"0:1"}:
            options["aspect"] = str(display_aspect_ratio)
        return options

    def __len__(self):
        return self.total_frames

    def __iter__(self):
        process_in = (
            ffmpeg.input(self.video_path)
            .output("pipe:", format="rawvideo", pix_fmt="bgr24")
            .global_args("-loglevel", "error")
            .run_async(pipe_stdout=True)
        )

        try:
            while True:
                in_bytes = process_in.stdout.read(self.width * self.height * 3)
                if not in_bytes:
                    break

                frame = np.frombuffer(in_bytes, np.uint8).reshape(
                    [self.height, self.width, 3]
                )
                yield frame
        finally:
            # 确保进程被清理
            process_in.stdout.close()
            if process_in.stderr:
                process_in.stderr.close()
            process_in.wait()


if __name__ == "__main__":
    from tqdm import tqdm

    video_path = Path("resources/dog_vs_sam.mp4")

    # 创建 VideoLoader 实例
    loader = VideoLoader(video_path)

    # 显示视频信息
    print(f"视频路径: {video_path}")
    print(f"分辨率: {loader.width}x{loader.height}")
    print(f"帧率: {loader.fps:.2f} fps")
    print(f"总帧数: {loader.total_frames}")
    print(f"时长: {loader.total_frames / loader.fps:.2f} 秒")
    print("-" * 50)

    # 遍历所有帧并显示进度
    frame_count = 0
    for frame in tqdm(loader, total=len(loader), desc="处理视频"):
        frame_count += 1

        # 每隔 30 帧显示一次信息（可选）
        if frame_count % 30 == 0:
            print(
                f"\n第 {frame_count} 帧 - shape: {frame.shape}, dtype: {frame.dtype}, "
                f"min: {frame.min()}, max: {frame.max()}"
            )

    print(f"\n处理完成！共处理 {frame_count} 帧")

    # 测试提前退出（验证资源清理）
    print("\n测试提前退出...")
    loader2 = VideoLoader(video_path)
    for i, frame in enumerate(loader2):
        if i >= 5:  # 只读取前 5 帧
            print(f"提前退出，已读取 {i+1} 帧")
            break
    print("资源已正确清理")
