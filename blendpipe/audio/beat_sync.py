from typing import Callable


def bpm_to_frame_markers(bpm: float, duration_seconds: float,
                          fps: int = 30,
                          subdivisions: int = 1) -> list[int]:
    """
    Returns list of frame numbers where beats (and subdivisions) occur.
    subdivisions=1 = quarter notes, 2 = eighth notes, 4 = sixteenth notes.
    """
    beat_interval = 60.0 / (bpm * subdivisions)
    markers = []
    t = 0.0
    while t <= duration_seconds:
        markers.append(int(round(t * fps)))
        t += beat_interval
    return markers


def sync_animations_to_beats(beat_frames: list[int],
                               callbacks: list[Callable],
                               skip_first: bool = False):
    """
    Calls animation callbacks in round-robin order at each beat frame.
    callbacks: list of callables accepting start_frame as kwarg.
    """
    start_idx = 1 if skip_first else 0
    for i, frame in enumerate(beat_frames[start_idx:]):
        cb = callbacks[i % len(callbacks)]
        cb(start_frame=frame)


def build_camera_cut_schedule(beat_frames: list[int],
                                cuts_per_n_beats: int = 4) -> list[int]:
    """Returns subset of beat frames for camera cuts (every N beats)."""
    return [f for i, f in enumerate(beat_frames) if i % cuts_per_n_beats == 0]


def build_flash_schedule(beat_frames: list[int]) -> list[int]:
    """Every beat is a potential flash/cut moment."""
    return beat_frames


def annotate_scene_with_markers(beat_frames: list[int], scene=None):
    """Adds timeline markers to Blender scene at beat positions."""
    import bpy
    if scene is None:
        scene = bpy.context.scene
    for i, frame in enumerate(beat_frames):
        marker = scene.timeline_markers.new(f"Beat_{i+1:03d}", frame=frame)
