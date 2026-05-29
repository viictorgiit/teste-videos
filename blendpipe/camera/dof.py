import bpy


def setup_dof(cam_obj, focus_distance=5.0, aperture_fstop=1.8,
              bokeh_blades=6):
    cam = cam_obj.data
    dof = cam.dof
    dof.use_dof = True
    dof.focus_distance = focus_distance
    dof.aperture_fstop = aperture_fstop
    dof.aperture_blades = bokeh_blades
    dof.aperture_rotation = 0.0
    dof.aperture_ratio = 1.0


def setup_dof_with_target(cam_obj, focus_object, aperture_fstop=1.8):
    cam = cam_obj.data
    dof = cam.dof
    dof.use_dof = True
    dof.focus_object = focus_object
    dof.aperture_fstop = aperture_fstop
    dof.aperture_blades = 6


def animate_dof_rack(cam_obj, near_dist, far_dist, rack_frame, duration=20):
    dof = cam_obj.data.dof
    dof.focus_distance = near_dist
    dof.keyframe_insert("focus_distance", frame=rack_frame)
    dof.focus_distance = far_dist
    dof.keyframe_insert("focus_distance", frame=rack_frame + duration)

    if cam_obj.data.animation_data and cam_obj.data.animation_data.action:
        for fc in cam_obj.data.animation_data.action.fcurves:
            if "focus_distance" in fc.data_path:
                for kp in fc.keyframe_points:
                    kp.interpolation = "BEZIER"
                    kp.handle_left_type = "AUTO_CLAMPED"
                    kp.handle_right_type = "AUTO_CLAMPED"


def animate_aperture(cam_obj, start_fstop, end_fstop,
                      start_frame, end_frame):
    dof = cam_obj.data.dof
    dof.aperture_fstop = start_fstop
    dof.keyframe_insert("aperture_fstop", frame=start_frame)
    dof.aperture_fstop = end_fstop
    dof.keyframe_insert("aperture_fstop", frame=end_frame)
