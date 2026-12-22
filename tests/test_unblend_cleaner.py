# Added by FrameMend Portable, an independent fork of linkedlist771/SoraWatermarkCleaner.
"""Tests for the Unblend cleaner with an invented mark and generated video."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

import cv2
import numpy as np
import torch
from safetensors.torch import save_file

_YOLO_CONFIG_ROOT = (
    Path(__file__).resolve().parents[1] / "gradio_outputs" / ".ultralytics"
)
(_YOLO_CONFIG_ROOT / "Ultralytics").mkdir(parents=True, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", str(_YOLO_CONFIG_ROOT))

from framemend.cleaner.unblend import detail
from framemend.cleaner.unblend.detail import DetailRestorer
from framemend.cleaner.unblend.frames import FramePatch, PlanarClip, read_clip
from framemend.cleaner.unblend.locate import (
    MarkFinder,
    MarkPlan,
    UnblendRefusal,
)
from framemend.cleaner.unblend.network import RepairNetwork, subtract_mark
from framemend.cleaner.unblend.profile import (
    MARK_FILE,
    PROFILE_MANIFEST,
    WEIGHTS_FILE,
    UnblendProfileError,
    load_profile,
    profile_installed,
)
from framemend.cleaner.unblend_cleaner import UnblendCleaner
from framemend.core import FrameMend
from framemend.schemas import CleanerType, OutputQuality
from framemend.utils.ffmpeg_utils import (
    check_ffmpeg_available,
    get_ffmpeg_executable,
)
from framemend.utils.video_utils import VideoLoader

WIDTH, HEIGHT = 480, 288
SPRITE_WIDTH, SPRITE_HEIGHT = 160, 80
SLOT = 30
MEASURED = 90
OPACITY = 0.8
ANCHORS = {
    "LT": ["L", 20, 16],
    "LM": ["L", 20, 104],
    "LB": ["L", 20, 192],
    "RT": ["R", 300, 16],
    "RM": ["R", 300, 104],
    "RB": ["R", 300, 192],
}
CYCLES = [["RB", "LM", "RT"], ["LB", "RM", "LT"]]
_FONT = cv2.FONT_HERSHEY_DUPLEX


def _draw_mark(side: str, name: str) -> np.ndarray:
    """Draw an invented mark: a disc, a product word, and an account name."""
    mark = np.zeros((SPRITE_HEIGHT, SPRITE_WIDTH), np.uint8)
    text_left = 64 if side == "L" else 6
    cv2.circle(mark, (32 if side == "L" else 128, 40), 24, 255, -1, cv2.LINE_AA)
    cv2.putText(mark, "DEMO", (text_left, 38), _FONT, 0.95, 255, 2, cv2.LINE_AA)
    cv2.putText(mark, name, (text_left, 62), _FONT, 0.5, 255, 1, cv2.LINE_AA)
    return mark.astype(np.float32) / 255 * OPACITY


def _schedule() -> tuple[np.ndarray, np.ndarray]:
    level = np.ones(SLOT, np.float32)
    slide = np.zeros(SLOT, np.int16)
    level[[0, 1, 2, 28, 29]] = [0, 1 / 3, 2 / 3, 2 / 3, 1 / 3]
    slide[[1, 29]] = 1
    repeats = MEASURED // SLOT
    return np.tile(level, repeats), np.tile(slide, repeats)


def write_profile(directory: Path, name: str = "@example") -> Path:
    """Write a complete profile with an untrained, therefore neutral, network."""
    directory.mkdir(parents=True, exist_ok=True)
    level, slide = _schedule()
    np.savez_compressed(
        directory / MARK_FILE,
        L=np.repeat(_draw_mark("L", name)[None], MEASURED, 0),
        R=np.repeat(_draw_mark("R", name)[None], MEASURED, 0),
        level=level,
        slide=slide,
    )
    save_file(
        RepairNetwork(frames=7, channels=8).state_dict(),
        str(directory / WEIGHTS_FILE),
    )
    files = {}
    for file_name in (MARK_FILE, WEIGHTS_FILE):
        payload = (directory / file_name).read_bytes()
        files[file_name] = {
            "sha256": hashlib.sha256(payload).hexdigest(),
            "size": len(payload),
        }
    manifest = {
        "format": 1,
        "name": name.lstrip("@"),
        "handle": name,
        "files": files,
        "video": {
            "frame_rate": 30,
            "sizes": [{"width": WIDTH, "height": HEIGHT, "anchors": ANCHORS}],
            "cycles": CYCLES,
        },
        "mark": {
            "luma": 235,
            "chroma": 128,
            "opacity": OPACITY,
            "slot_frames": SLOT,
            "schedule_frames": MEASURED,
            "reference_frame": 15,
            "text_box": {"L": [6, 72, 58, 156], "R": [6, 72, 2, 100]},
            "word_box": {"L": [12, 46, 60, 150], "R": [12, 46, 2, 92]},
            "name_box": {"L": [47, 70, 60, 150], "R": [47, 70, 2, 92]},
            "fade_steps": [[1, 0], [2 / 3, 0], [1 / 3, 1], [0, 0]],
            "end_step": [2 / 3, 0],
            "end_frames": 2,
        },
        "network": {
            "channels": 8,
            "offsets": [-4, -2, -1, 0, 1, 2, 4],
            "crop": [176, 88],
            "padding": [4, 4],
        },
    }
    (directory / PROFILE_MANIFEST).write_text(
        json.dumps(manifest),
        encoding="utf-8",
    )
    return directory


def make_picture(frames: int, width: int = WIDTH, height: int = HEIGHT) -> PlanarClip:
    """Return a drifting, textured picture without any mark."""
    generator = np.random.default_rng(7)
    noise = cv2.GaussianBlur(
        generator.normal(0, 60, (height, width * 2)).astype(np.float32),
        (0, 0),
        2.0,
    )
    rows, columns = np.mgrid[0:height, 0 : width * 2].astype(np.float32)
    texture = 105 + 45 * np.sin(columns / 37 + rows / 53) + 3 * noise
    clip = PlanarClip(width, height, frames)
    for frame in range(frames):
        luma = np.clip(np.rint(texture[:, frame * 2 : frame * 2 + width]), 20, 200)
        half = luma[::2, ::2]
        clip.append(luma, 128 + (half - 110) / 6, 128 - (half - 110) / 8)
    return clip


def stamp(clip: PlanarClip, name: str = "@example") -> list[str]:
    """Blend the invented mark over a clip the way an encoder's input has it."""
    level, slide = _schedule()
    used = []
    for frame in range(len(clip)):
        slot = frame // SLOT
        label = CYCLES[0][slot % 3]
        if slot == len(used):
            used.append(label)
        side, x, y = ANCHORS[label]
        strength = level[frame]
        if frame >= len(clip) - 2 and strength > 0.9:
            strength = 2 / 3
        matte = np.zeros((clip.height, clip.width), np.float32)
        matte[y : y + SPRITE_HEIGHT, x : x + SPRITE_WIDTH] = (
            np.roll(_draw_mark(side, name), slide[frame], 0) * strength
        )
        luma = clip.luma(frame)
        luma[...] = np.rint(luma * (1 - matte) + 235 * matte)
        small = matte.reshape(clip.height // 2, 2, clip.width // 2, 2).mean((1, 3))
        for plane in clip.chroma(frame):
            plane[...] = np.rint(plane * (1 - small) + 128 * small)
    return used


def copy_clip(clip: PlanarClip) -> PlanarClip:
    duplicate = PlanarClip(clip.width, clip.height, len(clip))
    for frame in range(len(clip)):
        duplicate.append(clip.luma(frame), *clip.chroma(frame))
    return duplicate


def write_video(clip: PlanarClip, path: Path, *, rate: int = 30) -> Path:
    """Encode losslessly with a tone as the sound track."""
    command = [
        get_ffmpeg_executable(),
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "yuv420p",
        "-s",
        f"{clip.width}x{clip.height}",
        "-r",
        str(rate),
        "-i",
        "pipe:0",
        "-f",
        "lavfi",
        "-i",
        f"sine=frequency=440:duration={len(clip) / rate}",
        "-c:v",
        "libx264",
        "-qp",
        "0",
        "-preset",
        "ultrafast",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        str(path),
    ]
    payload = b"".join(clip.frame_bytes(frame) for frame in range(len(clip)))
    subprocess.run(command, input=payload, check=True)
    return path


def stream_hash(path: Path, kind: str) -> str:
    """Return FFmpeg's hash of one compressed stream."""
    result = subprocess.run(
        [
            get_ffmpeg_executable(),
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(path),
            "-map",
            f"0:{kind}:0",
            "-c",
            "copy",
            "-f",
            "md5",
            "-",
        ],
        capture_output=True,
        check=True,
        text=True,
    )
    return result.stdout.strip()


def decode(path: Path, frames: int) -> PlanarClip:
    clip = read_clip(
        path,
        width=WIDTH,
        height=HEIGHT,
        expected_frames=frames,
        maximum_frames=frames,
    )
    assert clip is not None
    return clip


class PlanarClipTests(unittest.TestCase):
    def test_planes_are_views_of_one_frame_and_the_buffer_grows(self):
        clip = PlanarClip(4, 2, 1)
        for value in range(3):
            clip.append(
                np.full((2, 4), value, np.uint8),
                np.full((1, 2), 100 + value, np.uint8),
                np.full((1, 2), 200 + value, np.uint8),
            )
        self.assertEqual(len(clip), 3)
        clip.luma(1)[0, 0] = 77
        self.assertEqual(
            bytes(clip.frame_bytes(1)),
            bytes([77, 1, 1, 1, 1, 1, 1, 1, 101, 101, 201, 201]),
        )
        with self.assertRaises(IndexError):
            clip.luma(3)

    def test_patches_change_only_their_own_area(self):
        clip = PlanarClip(8, 8, 1)
        clip.append(*(np.zeros(shape, np.uint8) for shape in ((8, 8), (4, 4), (4, 4))))
        clip.apply(
            [
                FramePatch(
                    0,
                    2,
                    4,
                    np.full((2, 4), 9, np.uint8),
                    np.full((2, 1, 2), 5, np.uint8),
                )
            ]
        )
        self.assertEqual(int(clip.luma(0).sum()), 72)
        self.assertTrue((clip.luma(0)[2:4, 4:8] == 9).all())
        for plane in clip.chroma(0):
            self.assertEqual(int(plane.sum()), 10)
            self.assertTrue((plane[1, 2:4] == 5).all())

    def test_odd_dimensions_are_refused(self):
        with self.assertRaises(ValueError):
            PlanarClip(5, 4, 1)


class SubtractionTests(unittest.TestCase):
    def test_subtraction_inverts_the_blend(self):
        generator = torch.Generator().manual_seed(1)
        luma = torch.rand(1, 1, 8, 8, generator=generator)
        chroma = torch.rand(1, 1, 2, 4, 4, generator=generator)
        opacity = torch.full((1, 1, 8, 8), 0.8)
        shown_luma = luma * 0.2 + 0.8 * 235 / 255
        shown_chroma = chroma * 0.2 + 0.8 * 128 / 255
        found_luma, found_chroma, _ = subtract_mark(
            shown_luma,
            shown_chroma,
            opacity,
            mark_luma=235,
            mark_chroma=128,
        )
        self.assertLess(float((found_luma - luma).abs().max()), 1e-5)
        self.assertLess(float((found_chroma - chroma).abs().max()), 1e-5)


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def test_a_missing_profile_names_the_other_engines(self):
        self.assertFalse(profile_installed(self.root))
        with self.assertRaisesRegex(UnblendProfileError, "ProPainter"):
            load_profile(self.root)

    def test_a_profile_round_trips(self):
        profile = load_profile(write_profile(self.root))
        self.assertTrue(profile_installed(self.root))
        self.assertEqual(profile.handle, "@example")
        self.assertEqual(profile.sprite_size, (SPRITE_WIDTH, SPRITE_HEIGHT))
        self.assertEqual(profile.measured_frames, MEASURED)
        self.assertEqual(profile.schedule(0)[0], 0)

    def test_a_changed_file_is_refused(self):
        write_profile(self.root)
        path = self.root / WEIGHTS_FILE
        payload = bytearray(path.read_bytes())
        payload[-1] ^= 1
        path.write_bytes(payload)
        with self.assertRaisesRegex(UnblendProfileError, "damaged"):
            load_profile(self.root)

    def test_an_unknown_format_is_refused(self):
        write_profile(self.root)
        path = self.root / PROFILE_MANIFEST
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["format"] = 2
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(UnblendProfileError, "format 2"):
            load_profile(self.root)

    def test_a_profile_must_name_its_account(self):
        write_profile(self.root)
        path = self.root / PROFILE_MANIFEST
        manifest = json.loads(path.read_text(encoding="utf-8"))
        manifest["handle"] = ""
        path.write_text(json.dumps(manifest), encoding="utf-8")
        with self.assertRaisesRegex(UnblendProfileError, "does not name"):
            load_profile(self.root)

    def test_git_ignores_installed_profiles(self):
        root = Path(__file__).resolve().parents[1]
        ignored = (root / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn("resources/unblend/", ignored)
        self.assertIn("/models/", ignored)


class MarkFinderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.root, ignore_errors=True)
        cls.finder = MarkFinder(load_profile(write_profile(cls.root)))

    def test_every_position_is_found(self):
        clip = make_picture(80)
        used = stamp(clip)
        plan = self.finder.find(clip)
        self.assertEqual(
            [[place.side, place.x, place.y] for place in plan.positions],
            [ANCHORS[label] for label in used],
        )

    def test_a_clip_without_a_mark_gets_an_empty_plan(self):
        self.assertFalse(self.finder.find(make_picture(80)).marked)

    def test_another_accounts_mark_is_refused(self):
        for name in ("@somebody", "@exhibit", "@anna"):
            with self.subTest(name=name):
                clip = make_picture(80)
                stamp(clip, name)
                with self.assertRaisesRegex(UnblendRefusal, "another account"):
                    self.finder.find(clip)

    def test_one_foreign_position_is_enough_to_refuse(self):
        clip, foreign = make_picture(80), make_picture(80)
        stamp(clip)
        stamp(foreign, "@somebody")
        clip.apply(
            FramePatch(frame, 0, 0, foreign.luma(frame).copy())
            for frame in range(SLOT, 2 * SLOT)
        )
        with self.assertRaisesRegex(UnblendRefusal, "another account"):
            self.finder.find(clip)

    def test_a_washed_out_position_follows_the_known_cycle(self):
        clip = make_picture(80)
        # A white wall behind the second position hides the mark there.
        for frame in range(SLOT, 2 * SLOT):
            clip.luma(frame)[90:200, :200] = 234
        used = stamp(clip)
        plan = self.finder.find(clip)
        self.assertIn("cycle", plan.evidence)
        self.assertEqual(
            [[place.side, place.x, place.y] for place in plan.positions],
            [ANCHORS[label] for label in used],
        )

    def test_a_too_short_clip_is_refused(self):
        with self.assertRaisesRegex(UnblendRefusal, "too short"):
            self.finder.find(make_picture(6))


class DetailRestorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.root, ignore_errors=True)
        cls.profile = load_profile(write_profile(cls.root))
        cls.finder = MarkFinder(cls.profile)

    def _softened(self) -> tuple[PlanarClip, MarkPlan, PlanarClip]:
        """Return a repaired clip that lost its fine texture under the mark."""
        truth = make_picture(80)
        marked = copy_clip(truth)
        stamp(marked)
        plan = self.finder.find(marked)
        soft = copy_clip(truth)
        for frame in range(80):
            place = plan.positions[frame // SLOT]
            matte = np.zeros((HEIGHT, WIDTH), np.float32)
            matte[
                place.y : place.y + SPRITE_HEIGHT,
                place.x : place.x + SPRITE_WIDTH,
            ] = self.profile.applied_matte(place.side, frame)
            luma = soft.luma(frame)
            blurred = cv2.GaussianBlur(luma, (0, 0), 1.5)
            covered = matte > 0.1
            luma[covered] = blurred[covered]
        return soft, plan, truth

    def test_lost_texture_comes_back_without_specks(self):
        soft, plan, truth = self._softened()

        def errors() -> np.ndarray:
            return np.stack(
                [
                    np.abs(soft.luma(frame).astype(int) - truth.luma(frame))
                    for frame in range(80)
                ]
            )

        before = errors()
        patches = DetailRestorer(self.profile).patches(soft, plan)
        self.assertTrue(patches)
        soft.apply(patches)
        after = errors()
        self.assertLess(after.mean(), 0.8 * before.mean())
        # A torn flow must not leave single wrong pixels behind.
        self.assertLessEqual(int((after - before).max()), 12)

    def test_a_used_flow_estimator_is_never_started_again(self):
        # OpenCV keeps the last starting flow inside the object. Without a new
        # one it is used again, and read out of bounds in an area of another
        # size, which crashed the process now and then.
        create = detail._new_flow_estimator
        sizes = set()

        class StrictEstimator:
            def __init__(self):
                self._estimator = create()
                self._size = None

            def calc(self, picture, reference, guess):
                if self._size is not None and (
                    guess is None or picture.shape != self._size
                ):
                    raise AssertionError("a used flow estimator was started again")
                self._size = picture.shape
                sizes.add(picture.shape)
                return self._estimator.calc(picture, reference, guess)

        soft, plan, _ = self._softened()
        with patch.object(detail, "_new_flow_estimator", StrictEstimator):
            self.assertTrue(DetailRestorer(self.profile).patches(soft, plan))
        self.assertGreater(len(sizes), 1)


@unittest.skipUnless(check_ffmpeg_available(), "FFmpeg is required")
class UnblendRunTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(tempfile.mkdtemp())
        cls.addClassCleanup(shutil.rmtree, cls.root, ignore_errors=True)
        cls.profile = write_profile(cls.root / "profile")
        cls.picture = make_picture(80)
        marked = copy_clip(cls.picture)
        stamp(marked)
        cls.marked = write_video(marked, cls.root / "marked.mp4")

    def setUp(self):
        self.output = Path(tempfile.mkdtemp(dir=self.root))
        patches = (
            patch(
                "framemend.core.FrameMendWatermarkDetector",
                side_effect=AssertionError("Unblend must not load the detector"),
            ),
            patch(
                "framemend.cleaner.unblend.profile.UNBLEND_PROFILE_DIR",
                self.profile,
            ),
            patch(
                "framemend.cleaner.unblend_cleaner.get_device",
                return_value=torch.device("cpu"),
            ),
        )
        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    def engine(self) -> FrameMend:
        engine = FrameMend(cleaner_type="unblend")
        self.addCleanup(engine.close)
        return engine

    def test_the_picture_comes_back_and_the_rest_is_untouched(self):
        target = self.output / "clean.mkv"
        seen = []
        engine = self.engine()
        self.assertIn("no detector", engine.runtime_summary)
        self.assertIn("@example", engine.runtime_summary)
        engine.run(
            self.marked,
            target,
            progress_callback=seen.append,
            output_quality=OutputQuality.LOSSLESS_MASTER,
        )

        before, after = decode(self.marked, 80), decode(target, 80)
        level, _ = _schedule()
        for frame in range(80):
            _, x, y = ANCHORS[CYCLES[0][frame // SLOT % 3]]
            outside = np.ones((HEIGHT, WIDTH), bool)
            outside[
                y - 8 : y + SPRITE_HEIGHT + 8,
                x - 8 : x + SPRITE_WIDTH + 8,
            ] = False
            np.testing.assert_array_equal(
                after.luma(frame)[outside],
                before.luma(frame)[outside],
            )
            if level[frame] == 0:
                np.testing.assert_array_equal(
                    after.luma(frame),
                    before.luma(frame),
                )
            error = np.abs(
                after.luma(frame).astype(int) - self.picture.luma(frame)
            )[y : y + SPRITE_HEIGHT, x : x + SPRITE_WIDTH]
            # Eight-bit rounding under an 80 % mark allows 2.5 levels.
            self.assertLessEqual(int(np.percentile(error, 99.9)), 4)
            self.assertLess(float(error.mean()), 1.5)
            for found, true in zip(
                after.chroma(frame),
                self.picture.chroma(frame),
                strict=True,
            ):
                self.assertLessEqual(
                    int(np.abs(found.astype(int) - true).max()),
                    4,
                )
        self.assertEqual(stream_hash(target, "a"), stream_hash(self.marked, "a"))
        self.assertEqual(seen, sorted(seen))
        self.assertEqual(seen[-1], 99)
        self.assertEqual([item.name for item in self.output.iterdir()], ["clean.mkv"])

    def test_the_default_profile_keeps_format_and_frame_count(self):
        target = self.output / "clean.mp4"
        self.engine().run(self.marked, target)
        video = VideoLoader(target)
        self.assertEqual((video.width, video.height), (WIDTH, HEIGHT))
        self.assertEqual(video.video_info["pix_fmt"], "yuv420p")
        self.assertEqual(video.total_frames, 80)
        self.assertAlmostEqual(video.fps, 30)

    def test_an_unmarked_clip_is_passed_through_byte_for_byte(self):
        source = write_video(self.picture, self.output / "plain.mp4")
        target = self.output / "plain_clean.mp4"
        self.engine().run(source, target)
        self.assertEqual(target.read_bytes(), source.read_bytes())

    def _assert_refused(self, source: Path, message: str) -> None:
        folder = Path(tempfile.mkdtemp(dir=self.root))
        with self.assertRaisesRegex(UnblendRefusal, message):
            self.engine().run(source, folder / "clean.mp4")
        self.assertEqual(list(folder.iterdir()), [])

    def test_another_accounts_clip_leaves_no_output(self):
        clip = copy_clip(self.picture)
        stamp(clip, "@somebody")
        self._assert_refused(
            write_video(clip, self.output / "other.mp4"),
            "another account",
        )

    def test_unsupported_files_are_refused_before_processing(self):
        small = make_picture(20, 320, 240)
        self._assert_refused(
            write_video(small, self.output / "small.mp4"),
            "320x240 at 30 fps",
        )
        self._assert_refused(
            write_video(self.picture, self.output / "slow.mp4", rate=24),
            "at 24 fps",
        )
        self._assert_refused(
            write_video(make_picture(95), self.output / "long.mp4"),
            "first 3.0 seconds",
        )

    def test_a_visible_leftover_is_not_saved(self):
        with patch(
            "framemend.cleaner.unblend_cleaner.leftover_trace",
            return_value=(0.8, 0.02),
        ):
            self._assert_refused(self.marked, "did not come off cleanly")

    def test_cancellation_leaves_no_files(self):
        cancel_event = threading.Event()
        folder = Path(tempfile.mkdtemp(dir=self.root))

        def stop_while_encoding(percent: int) -> None:
            if percent > 75:
                cancel_event.set()

        with self.assertRaisesRegex(RuntimeError, "stopped"):
            self.engine().run(
                self.marked,
                folder / "clean.mp4",
                progress_callback=stop_while_encoding,
                cancel_event=cancel_event,
            )
        self.assertEqual(list(folder.iterdir()), [])

    def test_the_factory_builds_unblend_without_a_mask(self):
        engine = self.engine()
        self.assertIsInstance(engine.cleaner, UnblendCleaner)
        self.assertEqual(engine.cleaner_type, CleanerType.UNBLEND)
        self.assertEqual(engine.mask_padding, 0)
        self.assertIsNone(engine.detector)


if __name__ == "__main__":
    unittest.main()
