import bpy
from blendpipe.templates.base_template import BaseTemplate
from blendpipe.geometry_nodes.text_animations import (
    add_scale_in_text, add_fly_in_text, add_typewriter_text, add_fade_out_text
)
from blendpipe.geometry_nodes.particle_burst import add_legacy_burst, add_confetti_burst
from blendpipe.geometry_nodes.shape_morpher import add_rotation_animation, add_scale_pulse
from blendpipe.materials.pbr_library import get_material, apply_material
from blendpipe.core.scene_builder import configure_render


class ReelsTemplate(BaseTemplate):
    """9:16 vertical — TikTok, Instagram Reels, YouTube Shorts"""

    TEMPLATE_NAME = "reels"

    def _configure_resolution(self):
        # Override: vertical format
        configure_render(
            res_x=1080, res_y=1920,
            fps=self.fps,
            frame_end=self.total_frames,
        )
        from blendpipe.export.render_settings import set_render_output, apply_render_settings
        import os
        engine_arg = self.engine or "eevee"
        apply_render_settings("reels", engine_override=engine_arg,
                               samples_override=self.samples)
        bpy.context.scene.frame_start = 1
        bpy.context.scene.frame_end = self.total_frames
        bpy.context.scene.render.fps = self.fps

        frames_dir = os.path.join(
            self.output_dir, "frames", f"reels_{self.style_name}"
        )
        set_render_output(frames_dir, frame_format="PNG")

    def _build_scene_objects(self):
        style = self.style
        mid = self.total_frames // 2

        # Background plane
        bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 5, 0))
        bg = bpy.context.active_object
        bg.name = "Background"
        bg.rotation_euler.x = 1.5708
        bg_mat = bpy.data.materials.new("BGMat")
        bg_mat.use_nodes = True
        bg_mat.node_tree.nodes.clear()
        nodes = bg_mat.node_tree.nodes
        links = bg_mat.node_tree.links
        output = nodes.new("ShaderNodeOutputMaterial")
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = style.bg_color
        bsdf.inputs["Roughness"].default_value = 0.95
        links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
        bg.data.materials.append(bg_mat)

        # Hero 3D object
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.2, location=(0, 0, 0))
        hero = bpy.context.active_object
        hero.name = "HeroObject"
        add_rotation_animation(hero, start_frame=1, end_frame=self.total_frames,
                                rotations=1.5, axis="Y")
        add_scale_pulse(hero, start_frame=1, peak_frame=mid,
                         end_frame=self.total_frames)

        # Main text — vertical safe zone (bottom third)
        if self.text:
            text_anim = style.text_anim
            if text_anim == "scale_in":
                add_scale_in_text(self.text, location=(0, 0, -3.5),
                                   size=0.6, start_frame=10, duration=12)
            elif text_anim == "typewriter":
                add_typewriter_text(self.text, location=(0, 0, -3.5),
                                     size=0.6, start_frame=10,
                                     chars_per_second=6, fps=self.fps)
            else:  # fly_in
                add_fly_in_text(self.text, end_location=(0, 0, -3.5),
                                 size=0.6, start_frame=10, duration=15,
                                 direction="BOTTOM")

        # Particle burst on entry
        add_legacy_burst(origin=(0, 0, 0.5), start_frame=5, count=200,
                          color=style.particle_color, style="sparkle")

        # Subtitle / CTA text
        if self.duration > 5:
            cta_text = "SWIPE UP ↑"
            add_fly_in_text(cta_text, end_location=(0, 0, -4.5),
                             size=0.3, start_frame=int(self.total_frames * 0.7),
                             duration=10, direction="BOTTOM")

        self._hero_obj = hero

    def _apply_materials(self):
        if hasattr(self, "_hero_obj"):
            mat = get_material(self.style.primary_material)
            apply_material(self._hero_obj, mat)
