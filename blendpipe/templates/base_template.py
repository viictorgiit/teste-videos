import bpy
import os
from abc import ABC, abstractmethod
from datetime import datetime

from blendpipe.core.scene_builder import (
    reset_scene, configure_render, set_output_path,
    setup_world_color, setup_three_point_lighting, save_blend,
)
from blendpipe.styles.style_registry import StyleRegistry, StyleConfig
from blendpipe.compositor.presets import apply_style_compositor
from blendpipe.camera.cinematic import build_camera
from blendpipe.camera.dof import setup_dof
from blendpipe.camera.motion_blur import setup_motion_blur
from blendpipe.export.render_settings import apply_render_settings, set_render_output


class BaseTemplate(ABC):
    TEMPLATE_NAME = "base"

    def __init__(
        self,
        style: str = "cinematic",
        duration: int = 15,
        fps: int = 30,
        text: str = "",
        audio_path: str = "",
        bpm: float = 0.0,
        engine: str = None,
        output_dir: str = "./output",
        samples: int = None,
    ):
        self.style_name = style
        self.style: StyleConfig = StyleRegistry.get(style)
        self.duration = duration
        self.fps = fps
        self.total_frames = duration * fps
        self.text = text
        self.audio_path = audio_path
        self.bpm = bpm
        self.engine = engine
        self.output_dir = output_dir
        self.samples = samples

        self.beat_frames: list[int] = []
        self.camera_obj = None

    def build(self) -> str:
        print(f"[BlendPipe] Building {self.TEMPLATE_NAME} / {self.style_name} "
              f"({self.duration}s @ {self.fps}fps)")

        reset_scene()
        self._configure_resolution()
        self._setup_world()
        self._setup_lighting()
        self._build_scene_objects()
        self._apply_materials()
        self._setup_camera()
        self._setup_compositor()

        if self.audio_path and os.path.exists(self.audio_path):
            self._sync_audio()

        if self.bpm > 0:
            self._setup_beat_sync()

        output_path = self._save_blend()
        print(f"[BlendPipe] Saved: {output_path}")
        return output_path

    # ─── Sub-steps ────────────────────────────────────────────────────────

    def _configure_resolution(self):
        apply_render_settings(
            self.TEMPLATE_NAME,
            engine_override=self.engine,
            samples_override=self.samples,
        )
        scene = bpy.context.scene
        scene.frame_start = 1
        scene.frame_end = self.total_frames
        scene.render.fps = self.fps

        frames_dir = os.path.join(
            self.output_dir, "frames",
            f"{self.TEMPLATE_NAME}_{self.style_name}"
        )
        set_render_output(frames_dir, frame_format="PNG")

    def _setup_world(self):
        setup_world_color(color=self.style.bg_color)

    def _setup_lighting(self):
        setup_three_point_lighting(
            key_color=self.style.key_light_color[:3],
            fill_color=self.style.fill_light_color[:3],
            rim_color=self.style.rim_light_color[:3],
        )

    @abstractmethod
    def _build_scene_objects(self):
        """Build all 3D objects, text, particles, etc."""
        ...

    def _apply_materials(self):
        """Override to apply materials to scene objects."""
        pass

    def _setup_camera(self):
        cam_kwargs = {
            "start_frame": 1,
            "end_frame": self.total_frames,
            "fov_deg": 50.0,
        }
        anim = self.style.camera_animation
        if anim == "dolly":
            cam_kwargs.update({"start_pos": (0, -9, 0), "end_pos": (0, -5, 0)})
        elif anim == "push_in":
            cam_kwargs.update({"start_pos": (0, -11, 0), "end_pos": (0, -4, 0)})
        elif anim == "orbit":
            cam_kwargs.update({"radius": 7.0, "height": 2.0})
        elif anim == "crane":
            cam_kwargs.update({"start_pos": (0, -7, -2), "end_pos": (0, -7, 3)})
        elif anim == "static":
            cam_kwargs = {"location": (0, -8, 0), "fov_deg": 50.0}

        self.camera_obj = build_camera(anim, **cam_kwargs)

        if self.camera_obj:
            setup_dof(
                self.camera_obj,
                focus_distance=6.0,
                aperture_fstop=self.style.dof_fstop,
            )
            setup_motion_blur(shutter_angle=180.0)

    def _setup_compositor(self):
        apply_style_compositor(self.style.compositor_preset)

    def _sync_audio(self):
        from blendpipe.audio.audio_strip import import_audio_to_vse, set_audio_sync
        try:
            import_audio_to_vse(self.audio_path)
            set_audio_sync()
        except Exception as e:
            print(f"[BlendPipe] Audio import warning: {e}")

    def _setup_beat_sync(self):
        from blendpipe.audio.beat_sync import (
            bpm_to_frame_markers, annotate_scene_with_markers
        )
        self.beat_frames = bpm_to_frame_markers(
            self.bpm, self.duration, self.fps
        )
        annotate_scene_with_markers(self.beat_frames)

    def _save_blend(self) -> str:
        os.makedirs("./scenes", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.TEMPLATE_NAME}_{self.style_name}_{timestamp}.blend"
        filepath = os.path.abspath(os.path.join("./scenes", filename))
        save_blend(filepath)
        return filepath
