import bpy
import math as _math
from blendpipe.core.utils import set_interpolation_all, add_track_to_constraint


def _make_camera(name="Camera", location=(0, -8, 0), fov_deg=50.0):
    bpy.ops.object.camera_add(location=location)
    cam_obj = bpy.context.active_object
    cam_obj.name = name
    cam_obj.data.name = name
    cam_obj.data.lens = 50 * (50.0 / fov_deg) if fov_deg != 50.0 else 50.0
    bpy.context.scene.camera = cam_obj
    return cam_obj


def _make_target(name="CameraTarget", location=(0, 0, 0)):
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=location)
    target = bpy.context.active_object
    target.name = name
    return target


def dolly_camera(start_pos=(0, -8, 0), end_pos=(0, -5, 0),
                 start_frame=1, end_frame=90,
                 look_at=(0, 0, 0), fov_deg=50.0):
    cam_obj = _make_camera("DollyCamera", location=start_pos, fov_deg=fov_deg)
    target = _make_target("DollyTarget", location=look_at)
    add_track_to_constraint(cam_obj, target)

    cam_obj.location = start_pos
    cam_obj.keyframe_insert("location", frame=start_frame)
    cam_obj.location = end_pos
    cam_obj.keyframe_insert("location", frame=end_frame)
    set_interpolation_all(cam_obj, "BEZIER", "AUTO_CLAMPED")
    return cam_obj


def orbit_camera(radius=6.0, height=1.5, look_at=(0, 0, 0),
                 start_frame=1, end_frame=90,
                 start_angle=0.0, end_angle=None, fov_deg=50.0):
    if end_angle is None:
        end_angle = 2 * _math.pi

    pivot_loc = look_at
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=pivot_loc)
    pivot = bpy.context.active_object
    pivot.name = "OrbitPivot"

    start_x = look_at[0] + radius * _math.cos(start_angle)
    start_y = look_at[1] + radius * _math.sin(start_angle)
    cam_obj = _make_camera("OrbitCamera",
                           location=(start_x, start_y, look_at[2] + height),
                           fov_deg=fov_deg)
    cam_obj.parent = pivot

    # Relative position after parenting
    cam_obj.location = (radius, 0, height)

    target = _make_target("OrbitTarget", location=look_at)
    add_track_to_constraint(cam_obj, target)

    pivot.rotation_euler.z = start_angle
    pivot.keyframe_insert("rotation_euler", frame=start_frame)
    pivot.rotation_euler.z = end_angle
    pivot.keyframe_insert("rotation_euler", frame=end_frame)
    set_interpolation_all(pivot, "LINEAR")
    return cam_obj


def push_in_camera(start_pos=(0, -10, 0), end_pos=(0, -4, 0),
                   start_frame=1, end_frame=90,
                   look_at=(0, 0, 0), fov_deg=50.0):
    return dolly_camera(start_pos, end_pos, start_frame, end_frame, look_at, fov_deg)


def static_camera(location=(0, -8, 0), look_at=(0, 0, 0), fov_deg=50.0):
    cam_obj = _make_camera("StaticCamera", location=location, fov_deg=fov_deg)
    target = _make_target("StaticTarget", location=look_at)
    add_track_to_constraint(cam_obj, target)
    return cam_obj


def crane_camera(start_pos=(0, -8, -3), end_pos=(0, -8, 3),
                 start_frame=1, end_frame=90,
                 look_at=(0, 0, 0), fov_deg=50.0):
    cam_obj = _make_camera("CraneCamera", location=start_pos, fov_deg=fov_deg)
    target = _make_target("CraneTarget", location=look_at)
    add_track_to_constraint(cam_obj, target)

    cam_obj.location = start_pos
    cam_obj.keyframe_insert("location", frame=start_frame)
    cam_obj.location = end_pos
    cam_obj.keyframe_insert("location", frame=end_frame)
    set_interpolation_all(cam_obj, "BEZIER", "AUTO_CLAMPED")
    return cam_obj


CAMERA_BUILDERS = {
    "dolly": dolly_camera,
    "orbit": orbit_camera,
    "push_in": push_in_camera,
    "static": static_camera,
    "crane": crane_camera,
}


def build_camera(style: str, **kwargs):
    if style not in CAMERA_BUILDERS:
        raise ValueError(f"Unknown camera style '{style}'. Available: {list(CAMERA_BUILDERS)}")
    return CAMERA_BUILDERS[style](**kwargs)
