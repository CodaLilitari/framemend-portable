from __future__ import annotations

from dataclasses import dataclass
from math import ceil, hypot
from typing import Sequence

import numpy as np

from framemend.schemas import MaskCoverage

BBox = tuple[float, float, float, float]


@dataclass(frozen=True, slots=True)
class MaskCoveragePolicy:
    """Scene-local stabilization and mask-expansion policy."""

    smoothing_window_at_30fps: int
    size_quantile: float
    maximum_gap_at_30fps: int
    edge_hold_at_30fps: int
    extra_padding_ratio: float
    minimum_extra_padding: int
    maximum_extra_padding: int

    def __post_init__(self) -> None:
        if (
            self.smoothing_window_at_30fps < 1
            or self.smoothing_window_at_30fps % 2 == 0
        ):
            raise ValueError(
                "smoothing_window_at_30fps must be a positive odd number"
            )
        if not 0.5 <= self.size_quantile <= 1.0:
            raise ValueError("size_quantile must be in [0.5, 1.0]")
        if self.maximum_gap_at_30fps < 0 or self.edge_hold_at_30fps < 0:
            raise ValueError("temporal gap limits cannot be negative")
        if self.extra_padding_ratio < 0:
            raise ValueError("extra_padding_ratio cannot be negative")
        if not (
            0
            <= self.minimum_extra_padding
            <= self.maximum_extra_padding
        ):
            raise ValueError("extra padding bounds are invalid")

    def temporal_frames(self, fps: float) -> tuple[int, int, int]:
        """Scale temporal limits to preserve duration at different frame rates."""
        scale = max(float(fps), 1.0) / 30.0
        smoothing_window = max(
            1,
            int(round(self.smoothing_window_at_30fps * scale)),
        )
        if smoothing_window % 2 == 0:
            smoothing_window += 1
        maximum_gap = max(
            0,
            int(round(self.maximum_gap_at_30fps * scale)),
        )
        edge_hold = max(
            0,
            int(round(self.edge_hold_at_30fps * scale)),
        )
        return smoothing_window, maximum_gap, edge_hold


@dataclass(frozen=True, slots=True)
class BBoxStabilizationResult:
    """Stabilized boxes, safe boundaries, and diagnostics for one video."""

    boxes: tuple[BBox | None, ...]
    segment_boundaries: tuple[int, ...]
    accepted_detections: int
    local_only_detections: int
    interpolated_frames: int
    extended_frames: int
    tracks: int


_MASK_COVERAGE_POLICIES = {
    MaskCoverage.CONSERVATIVE: MaskCoveragePolicy(
        smoothing_window_at_30fps=3,
        size_quantile=0.50,
        maximum_gap_at_30fps=1,
        edge_hold_at_30fps=0,
        extra_padding_ratio=0.000,
        minimum_extra_padding=0,
        maximum_extra_padding=0,
    ),
    MaskCoverage.STANDARD: MaskCoveragePolicy(
        smoothing_window_at_30fps=5,
        size_quantile=0.75,
        maximum_gap_at_30fps=4,
        edge_hold_at_30fps=2,
        extra_padding_ratio=0.003,
        minimum_extra_padding=2,
        maximum_extra_padding=8,
    ),
    MaskCoverage.WIDER: MaskCoveragePolicy(
        smoothing_window_at_30fps=7,
        size_quantile=0.90,
        maximum_gap_at_30fps=8,
        edge_hold_at_30fps=4,
        extra_padding_ratio=0.008,
        minimum_extra_padding=4,
        maximum_extra_padding=20,
    ),
}

_MINIMUM_TRACK_HITS = 3
_MAXIMUM_SIZE_RATIO = 1.8
_MINIMUM_IOU = 0.15
_MAXIMUM_NORMALIZED_CENTER_DISTANCE = 0.06
_MINIMUM_DETECTION_CONFIDENCE = 0.25


def get_mask_coverage_policy(
    profile: MaskCoverage | str,
) -> MaskCoveragePolicy:
    """Return the immutable policy for a stable public profile value."""
    return _MASK_COVERAGE_POLICIES[MaskCoverage(profile)]


def get_extra_mask_padding(
    profile: MaskCoverage | str,
    width: int,
    height: int,
) -> int:
    """Return resolution-aware padding added to a cleaner's base margin."""
    policy = get_mask_coverage_policy(profile)
    short_edge = max(1, min(int(width), int(height)))
    scaled = int(ceil(short_edge * policy.extra_padding_ratio))
    return min(
        max(scaled, policy.minimum_extra_padding),
        policy.maximum_extra_padding,
    )


def _sanitize_bbox(
    bbox: BBox | Sequence[float] | None,
    width: int,
    height: int,
) -> BBox | None:
    if bbox is None or len(bbox) < 4:
        return None
    values = np.asarray(bbox[:4], dtype=np.float64)
    if not np.isfinite(values).all():
        return None
    x1, y1, x2, y2 = (float(value) for value in values)
    x1 = min(max(x1, 0.0), float(width))
    x2 = min(max(x2, 0.0), float(width))
    y1 = min(max(y1, 0.0), float(height))
    y2 = min(max(y2, 0.0), float(height))
    if x2 <= x1 or y2 <= y1:
        return None
    return x1, y1, x2, y2


def _normalized_boundaries(
    total_frames: int,
    boundaries: Sequence[int] | None,
) -> list[int]:
    normalized = {0, total_frames}
    if boundaries is not None:
        normalized.update(
            int(boundary)
            for boundary in boundaries
            if 0 < int(boundary) < total_frames
        )
    return sorted(normalized)


def _bbox_geometry(bbox: BBox) -> tuple[float, float, float, float]:
    x1, y1, x2, y2 = bbox
    bbox_width = x2 - x1
    bbox_height = y2 - y1
    return (
        (x1 + x2) / 2.0,
        (y1 + y2) / 2.0,
        bbox_width,
        bbox_height,
    )


def _bbox_iou(left: BBox, right: BBox) -> float:
    intersection_width = max(
        0.0,
        min(left[2], right[2]) - max(left[0], right[0]),
    )
    intersection_height = max(
        0.0,
        min(left[3], right[3]) - max(left[1], right[1]),
    )
    intersection = intersection_width * intersection_height
    if intersection <= 0:
        return 0.0
    left_area = (left[2] - left[0]) * (left[3] - left[1])
    right_area = (right[2] - right[0]) * (right[3] - right[1])
    return intersection / max(left_area + right_area - intersection, 1e-9)


def _boxes_are_compatible(
    left: BBox,
    right: BBox,
    width: int,
    height: int,
) -> bool:
    left_cx, left_cy, left_width, left_height = _bbox_geometry(left)
    right_cx, right_cy, right_width, right_height = _bbox_geometry(right)
    size_ratio = max(
        left_width / right_width,
        right_width / left_width,
        left_height / right_height,
        right_height / left_height,
    )
    if size_ratio > _MAXIMUM_SIZE_RATIO:
        return False
    normalized_center_distance = hypot(
        (left_cx - right_cx) / max(float(width), 1.0),
        (left_cy - right_cy) / max(float(height), 1.0),
    )
    return (
        _bbox_iou(left, right) >= _MINIMUM_IOU
        or normalized_center_distance <= _MAXIMUM_NORMALIZED_CENTER_DISTANCE
    )


def _location_boundaries(
    boxes: Sequence[BBox | None],
    width: int,
    height: int,
    scene_boundaries: Sequence[int],
) -> list[int]:
    boundaries = set(scene_boundaries)
    for scene_left, scene_right in zip(
        scene_boundaries[:-1],
        scene_boundaries[1:],
    ):
        valid_indices = [
            index
            for index in range(scene_left, scene_right)
            if boxes[index] is not None
        ]
        if not valid_indices:
            continue

        location_groups = [[valid_indices[0]]]
        for frame_index in valid_indices[1:]:
            previous_index = location_groups[-1][-1]
            previous_box = boxes[previous_index]
            current_box = boxes[frame_index]
            if (
                previous_box is not None
                and current_box is not None
                and _boxes_are_compatible(
                    previous_box,
                    current_box,
                    width,
                    height,
                )
            ):
                location_groups[-1].append(frame_index)
            else:
                location_groups.append([frame_index])

        boundary_starts = {
            group[0]
            for group in location_groups[1:]
        }
        if (
            len(location_groups) > 1
            and len(location_groups[0]) == 1
            and len(location_groups[1]) >= _MINIMUM_TRACK_HITS
        ):
            boundary_starts.discard(location_groups[1][0])
        if (
            len(location_groups) > 1
            and len(location_groups[-1]) == 1
            and len(location_groups[-2]) >= _MINIMUM_TRACK_HITS
        ):
            boundary_starts.discard(location_groups[-1][0])
        for position in range(1, len(location_groups) - 1):
            middle = location_groups[position]
            previous_box = boxes[location_groups[position - 1][-1]]
            following_box = boxes[location_groups[position + 1][0]]
            if (
                len(middle) == 1
                and previous_box is not None
                and following_box is not None
                and _boxes_are_compatible(
                    previous_box,
                    following_box,
                    width,
                    height,
                )
            ):
                # Keep a one-frame spatial outlier masked locally without
                # needlessly splitting the surrounding temporal context.
                boundary_starts.discard(middle[0])
                boundary_starts.discard(
                    location_groups[position + 1][0]
                )
        boundaries.update(boundary_starts)
    return sorted(boundaries)


def _detection_tracks(
    indices: Sequence[int],
    boxes: Sequence[BBox | None],
    maximum_gap_frames: int,
    width: int,
    height: int,
) -> list[list[int]]:
    tracks: list[list[int]] = []
    for index in indices:
        bbox = boxes[index]
        if bbox is None:
            continue
        candidates = [
            (track[-1], position)
            for position, track in enumerate(tracks)
            if (
                index - track[-1] <= maximum_gap_frames + 1
                and boxes[track[-1]] is not None
                and _boxes_are_compatible(
                    boxes[track[-1]],
                    bbox,
                    width,
                    height,
                )
            )
        ]
        if candidates:
            _, position = max(candidates)
            tracks[position].append(index)
        else:
            tracks.append([index])
    return sorted(tracks, key=lambda track: track[0])


def _centered_window_indices(
    component: Sequence[int],
    target_index: int,
    window_size: int,
) -> list[int]:
    half_window = window_size // 2
    return [
        candidate
        for candidate in component
        if abs(candidate - target_index) <= half_window
    ]


def _smooth_detection_boxes(
    component: Sequence[int],
    boxes: Sequence[BBox | None],
    policy: MaskCoveragePolicy,
    smoothing_window: int,
    width: int,
    height: int,
) -> dict[int, BBox]:
    smoothed: dict[int, BBox] = {}
    for frame_index in component:
        target_box = boxes[frame_index]
        if target_box is None:
            continue
        local_indices = _centered_window_indices(
            component,
            frame_index,
            smoothing_window,
        )
        compatible_boxes = [
            boxes[candidate]
            for candidate in local_indices
            if boxes[candidate] is not None
            and _boxes_are_compatible(
                target_box,
                boxes[candidate],
                width,
                height,
            )
        ]
        if len(compatible_boxes) < _MINIMUM_TRACK_HITS:
            smoothed[frame_index] = target_box
            continue
        geometry = np.asarray(
            [_bbox_geometry(bbox) for bbox in compatible_boxes],
            dtype=np.float64,
        )
        center_x = float(np.median(geometry[:, 0]))
        center_y = float(np.median(geometry[:, 1]))
        bbox_width = float(
            np.quantile(geometry[:, 2], policy.size_quantile)
        )
        bbox_height = float(
            np.quantile(geometry[:, 3], policy.size_quantile)
        )
        candidate_box = (
            max(0.0, center_x - bbox_width / 2.0),
            max(0.0, center_y - bbox_height / 2.0),
            min(float(width), center_x + bbox_width / 2.0),
            min(float(height), center_y + bbox_height / 2.0),
        )
        # Stabilization may expand a raw detection, but never move or shrink
        # the removal mask so far that known watermark pixels fall outside it.
        smoothed[frame_index] = (
            min(target_box[0], candidate_box[0]),
            min(target_box[1], candidate_box[1]),
            max(target_box[2], candidate_box[2]),
            max(target_box[3], candidate_box[3]),
        )
    return smoothed


def _interpolate_bbox(left: BBox, right: BBox, fraction: float) -> BBox:
    return tuple(
        float(start + (end - start) * fraction)
        for start, end in zip(left, right)
    )


def stabilize_bboxes(
    boxes: Sequence[BBox | Sequence[float] | None],
    confidences: Sequence[float | None] | None,
    scene_boundaries: Sequence[int] | None,
    *,
    width: int,
    height: int,
    fps: float,
    profile: MaskCoverage | str = MaskCoverage.STANDARD,
) -> BBoxStabilizationResult:
    """Validate and stabilize boxes without crossing scene/location changes.

    A track needs three nearby detections before it can be smoothed or
    propagated. An isolated valid detection remains on its original frame,
    but it cannot poison the rest of the shot.
    """
    if width < 1 or height < 1:
        raise ValueError("frame dimensions must be positive")
    total_frames = len(boxes)
    if confidences is not None and len(confidences) != total_frames:
        raise ValueError("confidences and boxes must have the same length")
    if total_frames == 0:
        return BBoxStabilizationResult((), (0,), 0, 0, 0, 0, 0)

    sanitized_boxes = [
        _sanitize_bbox(bbox, width, height)
        for bbox in boxes
    ]
    if confidences is not None:
        for index, confidence in enumerate(confidences):
            if sanitized_boxes[index] is None or confidence is None:
                continue
            numeric_confidence = float(confidence)
            if (
                not np.isfinite(numeric_confidence)
                or numeric_confidence < _MINIMUM_DETECTION_CONFIDENCE
            ):
                sanitized_boxes[index] = None
    normalized_scenes = _normalized_boundaries(
        total_frames,
        scene_boundaries,
    )
    boundaries = _location_boundaries(
        sanitized_boxes,
        width,
        height,
        normalized_scenes,
    )
    policy = get_mask_coverage_policy(profile)
    smoothing_window, maximum_gap, edge_hold = policy.temporal_frames(fps)
    stabilized: list[BBox | None] = list(sanitized_boxes)
    accepted_detections = 0
    interpolated_frames = 0
    extended_frames = 0
    track_count = 0
    scene_boundary_set = set(normalized_scenes)

    for segment_left, segment_right in zip(boundaries[:-1], boundaries[1:]):
        detection_indices = [
            index
            for index in range(segment_left, segment_right)
            if sanitized_boxes[index] is not None
        ]
        if not detection_indices:
            continue
        segment_length = segment_right - segment_left
        is_complete_scene = (
            segment_left in scene_boundary_set
            and segment_right in scene_boundary_set
        )
        required_hits = _MINIMUM_TRACK_HITS
        if is_complete_scene and segment_length < _MINIMUM_TRACK_HITS:
            required_hits = segment_length
        components = _detection_tracks(
            detection_indices,
            sanitized_boxes,
            maximum_gap,
            width,
            height,
        )

        for component in components:
            if len(component) < required_hits:
                continue
            smoothed = _smooth_detection_boxes(
                component,
                sanitized_boxes,
                policy,
                smoothing_window,
                width,
                height,
            )
            if len(smoothed) != len(component):
                continue

            track_count += 1
            accepted_detections += len(component)
            for frame_index, bbox in smoothed.items():
                stabilized[frame_index] = bbox

            for left_index, right_index in zip(component[:-1], component[1:]):
                left_box = smoothed[left_index]
                right_box = smoothed[right_index]
                gap = right_index - left_index - 1
                for offset in range(1, gap + 1):
                    frame_index = left_index + offset
                    if stabilized[frame_index] is None:
                        stabilized[frame_index] = _interpolate_bbox(
                            left_box,
                            right_box,
                            offset / (gap + 1),
                        )
                        interpolated_frames += 1

            if component[0] == detection_indices[0]:
                first_index = component[0]
                first_box = smoothed[first_index]
                for frame_index in range(
                    first_index - 1,
                    max(
                        segment_left - 1,
                        first_index - edge_hold - 1,
                    ),
                    -1,
                ):
                    if stabilized[frame_index] is None:
                        stabilized[frame_index] = first_box
                        extended_frames += 1

            if component[-1] == detection_indices[-1]:
                last_index = component[-1]
                last_box = smoothed[last_index]
                for frame_index in range(
                    last_index + 1,
                    min(segment_right, last_index + edge_hold + 1),
                ):
                    if stabilized[frame_index] is None:
                        stabilized[frame_index] = last_box
                        extended_frames += 1

    raw_detections = sum(bbox is not None for bbox in sanitized_boxes)
    return BBoxStabilizationResult(
        boxes=tuple(stabilized),
        segment_boundaries=tuple(boundaries),
        accepted_detections=accepted_detections,
        local_only_detections=raw_detections - accepted_detections,
        interpolated_frames=interpolated_frames,
        extended_frames=extended_frames,
        tracks=track_count,
    )
