import bpy
from blendpipe.templates.base_template import BaseTemplate
from blendpipe.geometry_nodes.text_animations import (
    add_scale_in_text, add_fly_in_text, add_typewriter_text
)
from blendpipe.geometry_nodes.particle_burst import add_legacy_burst, add_sparkle_trail
from blendpipe.geometry_nodes.shape_morpher import (
    add_rotation_animation, add_scale_pulse, morph_sphere_to_cube
)
from blendpipe.materials.pbr_library import get_material, apply_material
from blendpipe.materials.procedural_tex import make_voronoi_material
from blendpipe.simulations.cloth_fluid import add_rigid_body, add_rigid_body_floor
from blendpipe.export.render_settings import apply_render_settings, set_render_output
import os


class YouTubeTemplate(BaseTemplate):
    """16:9 high-quality — YouTube long-form, cinematic, 4K capable"""

    TEMPLATE_NAME = "youtube"

    def _configure_resolution(self):
        apply_render_settings(
            "youtube",
            engine_override=self.engine,
            samples_override=self.samples,
        )
        bpy.context.scene.frame_start = 1
        bpy.context.scene.frame_end = self.total_frames
        bpy.context.scene.render.fps = self.fps

        frames_dir = os.path.join(
            self.output_dir, "frames", f"youtube_{self.style_name}"
        )
        set_render_output(frames_dir, frame_format="PNG")

    def _build_scene_objects(self):
        style = self.style
        quarter = self.total_frames // 4

        # Ground plane with reflective material
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -2))
        floor = bpy.context.active_object
        floor.name = "GroundPlane"
        floor_mat = make_voronoi_material(
            color1=tuple(max(0, c - 0.02) for c in style.bg_color[:3]) + (1.0,),
            color2=tuple(min(1, c + 0.05) for c in style.bg_color[:3]) + (1.0,),
            scale=15.0,
            emission_strength=0.3,
            name="FloorVoronoi"
        )
        floor.data.materials.append(floor_mat)
        add_rigid_body_floor(location=(0, 0, -2))

        # Primary hero object
        bpy.ops.mesh.primitive_torus_add(
            major_radius=1.5, minor_radius=0.4,
            location=(0, 0, 0),
            major_segments=48, minor_segments=16
        )
        hero = bpy.context.active_object
        hero.name = "HeroTorus"
        add_rotation_animation(hero, 1, self.total_frames, rotations=3.0, axis="Z")
        add_rotation_animation(hero, 1, self.total_frames, rotations=1.0, axis="X")
        self._hero_obj = hero

        # Secondary morphing object
        morph_obj = morph_sphere_to_cube(
            start_frame=quarter,
            duration=quarter,
            location=(3.5, 0, 0)
        )
        add_scale_pulse(morph_obj, quarter, quarter * 2, quarter * 3)

        # Orbiting accent objects
        for i in range(5):
            import math
            angle = (i / 5) * 2 * math.pi
            r = 3.0
            bpy.ops.mesh.primitive_ico_sphere_add(
                radius=0.25,
                location=(r * math.cos(angle), r * math.sin(angle), 0),
                subdivisions=3
            )
            orb = bpy.context.active_object
            orb.name = f"Orbiter_{i}"

            bpy.ops.object.empty_add(location=(0, 0, 0))
            pivot = bpy.context.active_object
            orb.parent = pivot

            phase_offset = i * (self.total_frames // 5)
            pivot.rotation_euler.z = 0
            pivot.keyframe_insert("rotation_euler", frame=1 + phase_offset)
            pivot.rotation_euler.z = 2 * math.pi
            pivot.keyframe_insert("rotation_euler",
                                   frame=self.total_frames + phase_offset)

            from blendpipe.core.utils import set_interpolation_all
            set_interpolation_all(pivot, "LINEAR")

        # Multiple text layers
        if self.text:
            add_scale_in_text(self.text, location=(0, 0, 3.5),
                               size=0.9, start_frame=5, duration=18)

        if self.duration > 20:
            add_fly_in_text("SUBSCRIBE", end_location=(-3.5, 0, -2.5),
                             size=0.4, start_frame=int(self.total_frames * 0.6),
                             duration=15, direction="LEFT")
            add_fly_in_text("LIKE & SHARE", end_location=(3.5, 0, -2.5),
                             size=0.4, start_frame=int(self.total_frames * 0.65),
                             duration=15, direction="RIGHT")

        if self.duration > 30:
            add_scale_in_text("WATCH TILL END", location=(0, 0, -3.5),
                               size=0.35, start_frame=int(self.total_frames * 0.85),
                               duration=12)

        # Dramatic particle effects
        add_legacy_burst(origin=(0, 0, 2), start_frame=3, count=400,
                          color=style.particle_color, style="sparkle")

        if self.duration > 15:
            add_sparkle_trail(origin=(0, 0, 0), start_frame=quarter,
                               end_frame=quarter * 3, count=300)

    def _apply_materials(self):
        if hasattr(self, "_hero_obj"):
            mat = get_material(self.style.primary_material)
            apply_material(self._hero_obj, mat)
