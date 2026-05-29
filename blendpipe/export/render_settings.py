import bpy
from blendpipe.core.scene_builder import get_eevee, get_eevee_engine_name

PLATFORM_PRESETS = {
    "ads": {
        "res_x": 1920, "res_y": 1080, "fps": 30,
        "engine": "EEVEE", "samples": 64,
        "description": "Horizontal 16:9 — YouTube ads, Facebook, LinkedIn",
    },
    "reels": {
        "res_x": 1080, "res_y": 1920, "fps": 30,
        "engine": "EEVEE", "samples": 64,
        "description": "Vertical 9:16 — TikTok, Instagram Reels, YouTube Shorts",
    },
    "youtube": {
        "res_x": 3840, "res_y": 2160, "fps": 24,
        "engine": "CYCLES", "samples": 256,
        "use_denoising": True,
        "description": "4K 16:9 — YouTube long-form, cinematic quality",
    },
    "square": {
        "res_x": 1080, "res_y": 1080, "fps": 30,
        "engine": "EEVEE", "samples": 64,
        "description": "Square 1:1 — Instagram feed posts",
    },
    "story": {
        "res_x": 1080, "res_y": 1920, "fps": 60,
        "engine": "EEVEE", "samples": 32,
        "description": "Vertical 9:16 60fps — Smooth Stories and Reels",
    },
}


def apply_render_settings(template: str, engine_override: str = None,
                           samples_override: int = None, scene=None):
    if scene is None:
        scene = bpy.context.scene

    preset = PLATFORM_PRESETS.get(template, PLATFORM_PRESETS["ads"])

    # Resolve engine
    if engine_override:
        engine = get_eevee_engine_name() if engine_override == "eevee" else "CYCLES"
    elif preset["engine"] == "EEVEE":
        engine = get_eevee_engine_name()
    else:
        engine = preset["engine"]

    samples = samples_override or preset["samples"]

    scene.render.engine = engine
    scene.render.resolution_x = preset["res_x"]
    scene.render.resolution_y = preset["res_y"]
    scene.render.fps = preset["fps"]
    scene.render.resolution_percentage = 100

    if engine == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_denoising = preset.get("use_denoising", False)
        try:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
        scene.cycles.device = "GPU"
        try:
            scene.cycles.use_adaptive_sampling = True
            scene.cycles.adaptive_threshold = 0.01
        except Exception:
            pass
    else:
        eevee = get_eevee(scene)
        try:
            eevee.taa_render_samples = samples
        except AttributeError:
            pass
        try:
            eevee.use_bloom = True
        except AttributeError:
            pass
        try:
            eevee.use_motion_blur = True
        except AttributeError:
            pass
        try:
            eevee.use_ssr = True
            eevee.use_ssr_refraction = True
        except AttributeError:
            pass
        try:
            eevee.use_gtao = True
        except AttributeError:
            pass


def set_render_output(output_dir: str, frame_format="PNG", scene=None):
    if scene is None:
        scene = bpy.context.scene
    import os
    os.makedirs(output_dir, exist_ok=True)
    scene.render.filepath = os.path.join(output_dir, "frame_")
    scene.render.image_settings.file_format = frame_format
    if frame_format == "PNG":
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.image_settings.color_depth = "16"
    elif frame_format == "OPEN_EXR":
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.image_settings.color_depth = "32"
        scene.render.image_settings.exr_codec = "ZIP"
