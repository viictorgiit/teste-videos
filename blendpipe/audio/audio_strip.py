import bpy
import os


def import_audio_to_vse(audio_path: str, scene=None,
                         channel: int = 1, frame_start: int = 1):
    if scene is None:
        scene = bpy.context.scene

    audio_path = os.path.abspath(audio_path)
    if not os.path.exists(audio_path):
        raise FileNotFoundError(f"Audio file not found: {audio_path}")

    if not scene.sequence_editor:
        scene.sequence_editor_create()

    strip = scene.sequence_editor.sequences.new_sound(
        name="AudioTrack",
        filepath=audio_path,
        channel=channel,
        frame_start=frame_start,
    )
    strip.volume = 1.0
    return strip


def set_audio_sync(scene=None):
    if scene is None:
        scene = bpy.context.scene
    scene.sync_mode = "AUDIO_SYNC"


def set_audio_volume(strip, volume: float):
    strip.volume = max(0.0, min(2.0, volume))


def mute_audio(strip, muted: bool = True):
    strip.mute = muted
