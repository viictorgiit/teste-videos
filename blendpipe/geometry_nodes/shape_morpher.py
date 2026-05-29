import bpy
from blendpipe.core.utils import set_interpolation_all


def add_shape_key_morph(mesh_obj, target_positions: list,
                         start_frame: int, duration: int = 30,
                         name="Morphed") -> bpy.types.ShapeKey:
    bpy.context.view_layer.objects.active = mesh_obj
    mesh_obj.select_set(True)

    # Ensure basis exists
    if not mesh_obj.data.shape_keys:
        bpy.ops.object.shape_key_add(from_mix=False)
        mesh_obj.data.shape_keys.key_blocks[0].name = "Basis"

    # Add target shape key
    bpy.ops.object.shape_key_add(from_mix=False)
    sk = mesh_obj.data.shape_keys.key_blocks[-1]
    sk.name = name

    # Set target vertex positions
    for i, pos in enumerate(target_positions):
        if i < len(sk.data):
            sk.data[i].co = pos

    # Animate influence
    sk.value = 0.0
    sk.keyframe_insert("value", frame=start_frame)
    sk.value = 1.0
    sk.keyframe_insert("value", frame=start_frame + duration)

    if mesh_obj.data.shape_keys.animation_data and \
       mesh_obj.data.shape_keys.animation_data.action:
        for fc in mesh_obj.data.shape_keys.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = "AUTO_CLAMPED"
                kp.handle_right_type = "AUTO_CLAMPED"

    return sk


def morph_sphere_to_cube(start_frame=1, duration=30, location=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.5, location=location,
                                          segments=8, ring_count=6)
    sphere = bpy.context.active_object
    sphere.name = "MorphObject"

    bpy.context.view_layer.objects.active = sphere
    if not sphere.data.shape_keys:
        bpy.ops.object.shape_key_add(from_mix=False)

    bpy.ops.object.shape_key_add(from_mix=False)
    cube_key = sphere.data.shape_keys.key_blocks[-1]
    cube_key.name = "CubeShape"

    # Map sphere vertices to cube positions
    import mathutils
    for i, v in enumerate(sphere.data.vertices):
        co = v.co.copy()
        # Normalize to cube by clamping
        max_component = max(abs(co.x), abs(co.y), abs(co.z))
        if max_component > 0:
            scale = 1.3 / max_component
            cube_key.data[i].co = mathutils.Vector((
                co.x * scale,
                co.y * scale,
                co.z * scale,
            ))

    cube_key.value = 0.0
    cube_key.keyframe_insert("value", frame=start_frame)
    cube_key.value = 1.0
    cube_key.keyframe_insert("value", frame=start_frame + duration)

    return sphere


def add_scale_pulse(obj, start_frame: int, peak_frame: int, end_frame: int,
                     scale_min=0.8, scale_max=1.2):
    obj.scale = (scale_min, scale_min, scale_min)
    obj.keyframe_insert("scale", frame=start_frame)
    obj.scale = (scale_max, scale_max, scale_max)
    obj.keyframe_insert("scale", frame=peak_frame)
    obj.scale = (1.0, 1.0, 1.0)
    obj.keyframe_insert("scale", frame=end_frame)
    set_interpolation_all(obj, "BEZIER", "AUTO_CLAMPED")


def add_rotation_animation(obj, start_frame: int, end_frame: int,
                             rotations=1.0, axis="Z"):
    import math
    angle = rotations * 2 * math.pi

    axis_map = {"X": 0, "Y": 1, "Z": 2}
    axis_idx = axis_map.get(axis.upper(), 2)

    rot = list(obj.rotation_euler)
    rot[axis_idx] = 0.0
    obj.rotation_euler = rot
    obj.keyframe_insert("rotation_euler", frame=start_frame)

    rot[axis_idx] = angle
    obj.rotation_euler = rot
    obj.keyframe_insert("rotation_euler", frame=end_frame)

    set_interpolation_all(obj, "LINEAR")
