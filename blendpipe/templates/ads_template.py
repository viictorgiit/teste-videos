import bpy
from blendpipe.templates.base_template import BaseTemplate
from blendpipe.geometry_nodes.text_animations import (
    add_scale_in_text, add_fly_in_text, add_fade_out_text
)
from blendpipe.geometry_nodes.particle_burst import add_legacy_burst
from blendpipe.geometry_nodes.shape_morpher import (
    add_rotation_animation, morph_sphere_to_cube, add_scale_pulse
)
from blendpipe.materials.pbr_library import get_material, apply_material
from blendpipe.export.render_settings import apply_render_settings, set_render_output
import os


class AdsTemplate(BaseTemplate):
    """16:9 horizontal — YouTube ads, Facebook, LinkedIn, pre-roll"""

    TEMPLATE_NAME = "ads"

    def _configure_resolution(self):
        apply_render_settings(
            "ads",
            engine_override=self.engine,
            samples_override=self.samples,
        )
        bpy.context.scene.frame_start = 1
        bpy.context.scene.frame_end = self.total_frames
        bpy.context.scene.render.fps = self.fps

        frames_dir = os.path.join(
            self.output_dir, "frames", f"ads_{self.style_name}"
        )
        set_render_output(frames_dir, frame_format="PNG")

    def _build_scene_objects(self):
        style = self.style
        f_third = self.total_frames // 3

        # Reflective floor
        bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -1.5))
        floor = bpy.context.active_object
        floor.name = "Floor"
        floor_mat = bpy.data.materials.new("FloorMat")
        floor_mat.use_nodes = True
        floor_mat.node_tree.nodes.clear()
        nodes = floor_mat.node_tree.nodes
        links = floor_mat.node_tree.links
        output = nodes.new("ShaderNodeOutputMaterial")
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1.0)
        bsdf.inputs["Metallic"].default_value = 0.8
        bsdf.inputs["Roughness"].default_value = 0.2
        links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
        floor.data.materials.append(floor_mat)

        # Hero morphing object (sphere → cube)
        hero = morph_sphere_to_cube(start_frame=f_third,
                                     duration=f_third,
                                     location=(0, 0, 0))
        add_rotation_animation(hero, start_frame=1,
                                end_frame=self.total_frames,
                                rotations=2.0, axis="Y")
        self._hero_obj = hero

        # Accent spheres
        for i, (x_pos, y_pos) in enumerate([(-3, -1), (3, -1), (0, -2)]):
            bpy.ops.mesh.primitive_uv_sphere_add(
                radius=0.3,
                location=(x_pos, y_pos, -0.8),
                segments=16, ring_count=12
            )
            accent = bpy.context.active_object
            accent.name = f"Accent_{i}"
            add_scale_pulse(accent,
                             start_frame=1 + i * 5,
                             peak_frame=f_third + i * 5,
                             end_frame=self.total_frames,
                             scale_min=0.6, scale_max=1.1)

        # Headline text
        if self.text:
            add_scale_in_text(
                self.text,
                location=(0, 0, 2.5),
                size=0.7,
                start_frame=8,
                duration=15,
            )

        # Subtitle
        if self.duration > 10:
            add_fly_in_text(
                "DISCOVER MORE",
                end_location=(0, 0, 1.5),
                size=0.35,
                start_frame=int(self.total_frames * 0.4),
                duration=12,
                direction="LEFT",
            )

        # CTA at end
        if self.duration > 15:
            add_scale_in_text(
                "SHOP NOW →",
                location=(0, 0, -2.5),
                size=0.45,
                start_frame=int(self.total_frames * 0.75),
                duration=10,
            )

        # Particle burst
        add_legacy_burst(
            origin=(0, 0, 1),
            start_frame=3,
            count=150,
            color=style.particle_color,
        )

    def _apply_materials(self):
        if hasattr(self, "_hero_obj"):
            mat = get_material(self.style.primary_material)
            apply_material(self._hero_obj, mat)
