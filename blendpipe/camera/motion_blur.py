import bpy


def setup_motion_blur(shutter_angle=180.0, steps=2, scene=None):
    """
    shutter_angle: degrees (180° = standard cinematic, 360° = max blur)
    steps: motion blur samples (higher = smoother but slower)
    """
    if scene is None:
        scene = bpy.context.scene

    # Convert shutter angle to Blender's shutter value (0.0 - 1.0 range)
    # Blender shutter: 0.5 = 180 degrees (typical cinematic)
    shutter_value = shutter_angle / 360.0

    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = shutter_value

    if scene.render.engine == "CYCLES":
        try:
            scene.cycles.motion_blur_position = "CENTER"
        except AttributeError:
            pass
        try:
            scene.cycles.rolling_shutter_type = "NONE"
        except AttributeError:
            pass


def disable_motion_blur(scene=None):
    if scene is None:
        scene = bpy.context.scene
    scene.render.use_motion_blur = False


def set_object_motion_blur(obj, use_motion_blur=True, steps=1):
    obj.cycles_visibility.shadow = True
    try:
        obj.cycles.use_motion_blur = use_motion_blur
        obj.cycles.motion_blur_steps = steps
    except AttributeError:
        pass
