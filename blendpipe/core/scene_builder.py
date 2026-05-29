import bpy


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def get_eevee(scene=None):
    if scene is None:
        scene = bpy.context.scene
    try:
        return scene.eevee_next
    except AttributeError:
        return scene.eevee


def get_eevee_engine_name():
    scene = bpy.context.scene
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = candidate
            return candidate
        except TypeError:
            continue
    return "BLENDER_EEVEE"


def configure_render(
    engine=None,
    res_x=1920,
    res_y=1080,
    fps=30,
    frame_start=1,
    frame_end=900,
    use_motion_blur=True,
    samples=64,
    use_denoising=False,
    scene=None,
):
    if scene is None:
        scene = bpy.context.scene

    if engine is None:
        engine = get_eevee_engine_name()

    scene.render.engine = engine
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.fps = fps
    scene.frame_start = frame_start
    scene.frame_end = frame_end
    scene.render.use_motion_blur = use_motion_blur
    scene.render.film_transparent = False

    if engine == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_denoising = use_denoising
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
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
            eevee.use_motion_blur = use_motion_blur
        except AttributeError:
            pass


def set_output_path(path: str, file_format="PNG", scene=None):
    if scene is None:
        scene = bpy.context.scene
    scene.render.filepath = path
    scene.render.image_settings.file_format = file_format
    if file_format == "FFMPEG":
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
        scene.render.ffmpeg.audio_codec = "AAC"


def setup_world_color(color=(0.01, 0.01, 0.05, 1.0), scene=None):
    if scene is None:
        scene = bpy.context.scene
    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs["Color"].default_value = color
        bg_node.inputs["Strength"].default_value = 1.0


def setup_world_hdri(hdri_path: str, strength=1.0, scene=None):
    if scene is None:
        scene = bpy.context.scene
    world = bpy.data.worlds.new("WorldHDRI")
    scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()

    output = nodes.new("ShaderNodeOutputWorld")
    background = nodes.new("ShaderNodeBackground")
    env_tex = nodes.new("ShaderNodeTexEnvironment")
    mapping = nodes.new("ShaderNodeMapping")
    tex_coord = nodes.new("ShaderNodeTexCoord")

    try:
        img = bpy.data.images.load(hdri_path)
        env_tex.image = img
    except Exception:
        pass

    background.inputs["Strength"].default_value = strength
    links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], env_tex.inputs["Vector"])
    links.new(env_tex.outputs["Color"], background.inputs["Color"])
    links.new(background.outputs["Background"], output.inputs["Surface"])


def add_ambient_light(energy=1.0, color=(1.0, 1.0, 1.0)):
    bpy.ops.object.light_add(type="SUN", location=(0, 0, 10))
    sun = bpy.context.active_object
    sun.name = "AmbientLight"
    sun.data.energy = energy
    sun.data.color = color[:3]
    return sun


def add_key_light(location=(5, -5, 8), energy=500.0, color=(1.0, 0.95, 0.9)):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.active_object
    light.name = "KeyLight"
    light.data.energy = energy
    light.data.color = color[:3]
    light.data.size = 3.0
    return light


def add_fill_light(location=(-5, -3, 4), energy=150.0, color=(0.9, 0.95, 1.0)):
    bpy.ops.object.light_add(type="AREA", location=location)
    light = bpy.context.active_object
    light.name = "FillLight"
    light.data.energy = energy
    light.data.color = color[:3]
    light.data.size = 5.0
    return light


def add_rim_light(location=(0, 5, 6), energy=200.0, color=(0.8, 0.8, 1.0)):
    bpy.ops.object.light_add(type="SPOT", location=location)
    light = bpy.context.active_object
    light.name = "RimLight"
    light.data.energy = energy
    light.data.color = color[:3]
    light.data.spot_size = 0.8
    light.data.spot_blend = 0.3
    return light


def setup_three_point_lighting(key_color=(1.0, 0.95, 0.9),
                                fill_color=(0.9, 0.95, 1.0),
                                rim_color=(0.8, 0.8, 1.0)):
    key = add_key_light(color=key_color)
    fill = add_fill_light(color=fill_color)
    rim = add_rim_light(color=rim_color)
    return key, fill, rim


def save_blend(filepath: str):
    bpy.ops.wm.save_as_mainfile(filepath=filepath)
