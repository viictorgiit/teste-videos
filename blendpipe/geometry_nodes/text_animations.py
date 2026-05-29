import bpy
from blendpipe.core.utils import set_interpolation_all


def _add_text_object(text: str, location=(0, 0, 0), size=1.0,
                     align="CENTER", font_path=None):
    bpy.ops.object.text_add(location=location)
    obj = bpy.context.active_object
    obj.data.body = text
    obj.data.size = size
    obj.data.align_x = align
    obj.data.align_y = "CENTER"
    obj.data.extrude = 0.05
    obj.data.bevel_depth = 0.005

    if font_path:
        try:
            font = bpy.data.fonts.load(font_path)
            obj.data.font = font
        except Exception:
            pass

    return obj


def add_scale_in_text(text: str, location=(0, 0, 0), size=1.0,
                       start_frame=1, duration=12,
                       align="CENTER", font_path=None) -> bpy.types.Object:
    obj = _add_text_object(text, location, size, align, font_path)
    obj.name = f"Text_ScaleIn_{text[:12]}"

    obj.scale = (0.0, 0.0, 0.0)
    obj.keyframe_insert("scale", frame=start_frame)
    obj.scale = (1.0, 1.0, 1.0)
    obj.keyframe_insert("scale", frame=start_frame + duration)

    set_interpolation_all(obj, "BACK")
    return obj


def add_fly_in_text(text: str, end_location=(0, 0, 0), size=1.0,
                     start_frame=1, duration=15,
                     direction="LEFT", align="CENTER", font_path=None) -> bpy.types.Object:
    offsets = {
        "LEFT": (-12, 0, 0),
        "RIGHT": (12, 0, 0),
        "BOTTOM": (0, 0, -6),
        "TOP": (0, 0, 6),
    }
    offset = offsets.get(direction, offsets["LEFT"])
    start_location = tuple(e + o for e, o in zip(end_location, offset))

    obj = _add_text_object(text, start_location, size, align, font_path)
    obj.name = f"Text_FlyIn_{text[:12]}"

    obj.keyframe_insert("location", frame=start_frame)

    obj.location = end_location
    obj.keyframe_insert("location", frame=start_frame + duration)

    set_interpolation_all(obj, "EXPO")

    # Fade in via alpha (if material supports it)
    _add_text_fade(obj, start_frame, start_frame + duration)
    return obj


def add_typewriter_text(text: str, location=(0, 0, 0), size=1.0,
                         start_frame=1, chars_per_second=8,
                         fps=30, align="CENTER", font_path=None) -> list:
    """
    Simulates typewriter by creating text objects that progressively reveal characters.
    Returns list of (frame, char_count) steps.
    """
    chars_per_frame = max(1, chars_per_second // fps)
    objects = []

    # We animate the text body string length via a driver or by creating
    # one object per "state" and toggling visibility
    # Approach: single object, animate data.body via multiple keyframes
    obj = _add_text_object(text, location, size, align, font_path)
    obj.name = f"Text_Typewriter_{text[:12]}"

    total_chars = len(text)
    frames_per_char = max(1, fps // chars_per_second)

    # Animate by swapping body content each frame using NLA/shape approach
    # Best headless approach: use hide_viewport/render keyframes with multiple objects
    prev_obj = None
    for i in range(total_chars + 1):
        partial_text = text[:i] if i > 0 else " "
        frame = start_frame + i * frames_per_char

        char_obj = _add_text_object(partial_text, location, size, align, font_path)
        char_obj.name = f"Text_TW_{i:03d}"

        char_obj.hide_viewport = True
        char_obj.hide_render = True
        char_obj.keyframe_insert("hide_viewport", frame=frame - 1)
        char_obj.keyframe_insert("hide_render", frame=frame - 1)

        char_obj.hide_viewport = False
        char_obj.hide_render = False
        char_obj.keyframe_insert("hide_viewport", frame=frame)
        char_obj.keyframe_insert("hide_render", frame=frame)

        if prev_obj:
            prev_obj.hide_viewport = False
            prev_obj.hide_render = False
            prev_obj.keyframe_insert("hide_viewport", frame=frame - 1)
            prev_obj.keyframe_insert("hide_render", frame=frame - 1)
            prev_obj.hide_viewport = True
            prev_obj.hide_render = True
            prev_obj.keyframe_insert("hide_viewport", frame=frame)
            prev_obj.keyframe_insert("hide_render", frame=frame)

        objects.append(char_obj)
        prev_obj = char_obj

    # Remove the initial placeholder object
    bpy.data.objects.remove(obj, do_unlink=True)
    return objects


def add_fade_out_text(text_obj, start_frame: int, duration: int = 15):
    text_obj.scale = (1.0, 1.0, 1.0)
    text_obj.keyframe_insert("scale", frame=start_frame)
    text_obj.scale = (0.0, 0.0, 0.0)
    text_obj.keyframe_insert("scale", frame=start_frame + duration)
    set_interpolation_all(text_obj, "BEZIER", "AUTO_CLAMPED")


def _add_text_fade(obj, start_frame: int, end_frame: int):
    mat = bpy.data.materials.new(name=f"TextMat_{obj.name}")
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    mat.blend_method = "BLEND"

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)

    try:
        alpha_input = bsdf.inputs["Alpha"]
        alpha_input.default_value = 0.0
        alpha_input.keyframe_insert("default_value", frame=start_frame)
        alpha_input.default_value = 1.0
        alpha_input.keyframe_insert("default_value", frame=end_frame)
    except KeyError:
        pass

    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
