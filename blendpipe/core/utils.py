import bpy
import math


def insert_kf(obj, data_path: str, frame: int, index: int = -1):
    obj.keyframe_insert(data_path=data_path, frame=frame, index=index)


def _iter_fcurves(obj):
    """Iterate all fcurves for an object, supporting both Blender 5.0 layered
    actions and legacy actions."""
    if not obj.animation_data or not obj.animation_data.action:
        return
    action = obj.animation_data.action
    if action.is_action_legacy:
        yield from action.fcurves
    else:
        for layer in action.layers:
            for strip in layer.strips:
                for slot in action.slots:
                    try:
                        cbag = strip.channelbag(slot)
                        yield from cbag.fcurves
                    except Exception:
                        pass


def set_interpolation_all(obj, interp_type="BEZIER", handle_type="AUTO_CLAMPED"):
    for fc in _iter_fcurves(obj):
        for kp in fc.keyframe_points:
            kp.interpolation = interp_type
            if handle_type and interp_type == "BEZIER":
                try:
                    kp.handle_left_type = handle_type
                    kp.handle_right_type = handle_type
                except Exception:
                    pass


def set_interpolation_for_path(obj, data_path: str, interp_type="BEZIER",
                                handle_type="AUTO_CLAMPED"):
    for fc in _iter_fcurves(obj):
        if data_path in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = interp_type
                if interp_type == "BEZIER" and handle_type:
                    try:
                        kp.handle_left_type = handle_type
                        kp.handle_right_type = handle_type
                    except Exception:
                        pass


def ease_in_out(obj, data_path: str):
    set_interpolation_for_path(obj, data_path, "BEZIER", "AUTO_CLAMPED")


def ease_overshoot(obj, data_path: str):
    set_interpolation_for_path(obj, data_path, "BACK")


def ease_expo(obj, data_path: str):
    set_interpolation_for_path(obj, data_path, "EXPO")


def lerp(a, b, t):
    return a + (b - a) * t


def frames_to_seconds(frames: int, fps: int = 30) -> float:
    return frames / fps


def seconds_to_frames(seconds: float, fps: int = 30) -> int:
    return int(seconds * fps)


def frame_range(start: int, end: int, step: int = 1):
    return range(start, end + 1, step)


def animate_value(obj, data_path: str, start_frame: int, end_frame: int,
                  start_val, end_val, interp="BEZIER"):
    if isinstance(start_val, (list, tuple)):
        obj.path_resolve(data_path)[:] = list(start_val)
    else:
        try:
            parts = data_path.rsplit(".", 1)
            if len(parts) == 2:
                target = obj.path_resolve(parts[0])
                setattr(target, parts[1], start_val)
            else:
                setattr(obj, data_path, start_val)
        except Exception:
            pass
    insert_kf(obj, data_path, start_frame)

    if isinstance(end_val, (list, tuple)):
        obj.path_resolve(data_path)[:] = list(end_val)
    else:
        try:
            parts = data_path.rsplit(".", 1)
            if len(parts) == 2:
                target = obj.path_resolve(parts[0])
                setattr(target, parts[1], end_val)
            else:
                setattr(obj, data_path, end_val)
        except Exception:
            pass
    insert_kf(obj, data_path, end_frame)

    set_interpolation_for_path(obj, data_path, interp)


def look_at(obj, target_location):
    direction = (
        target_location[0] - obj.location.x,
        target_location[1] - obj.location.y,
        target_location[2] - obj.location.z,
    )
    rot_quat = (
        bpy.context.active_object.location - bpy.context.active_object.location
    )
    import mathutils
    loc = mathutils.Vector(obj.location)
    target = mathutils.Vector(target_location)
    direction = target - loc
    rot = direction.to_track_quat("-Z", "Y")
    obj.rotation_euler = rot.to_euler()


def add_track_to_constraint(obj, target_obj):
    constraint = obj.constraints.new("TRACK_TO")
    constraint.target = target_obj
    constraint.track_axis = "TRACK_NEGATIVE_Z"
    constraint.up_axis = "UP_Y"
    return constraint


def deselect_all():
    bpy.ops.object.select_all(action="DESELECT")


def select_object(obj):
    deselect_all()
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
