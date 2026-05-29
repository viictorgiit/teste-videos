import bpy
import random


def add_legacy_burst(origin=(0, 0, 0), start_frame=1, count=300,
                      lifetime_frames=60, color=(1.0, 0.8, 0.0, 1.0),
                      style="sparkle") -> bpy.types.Object:
    """
    Procedural particle burst using Blender's legacy particle system.
    More reliable headless than Geometry Nodes for physics sims.
    """
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.05, location=origin)
    emitter = bpy.context.active_object
    emitter.name = f"BurstEmitter_{style}"

    # Make emitter invisible in render
    emitter.hide_render = False

    bpy.context.view_layer.objects.active = emitter
    bpy.ops.object.particle_system_add()

    psys = emitter.particle_systems[0]
    psys.name = f"BurstPS_{style}"
    s = psys.settings
    s.name = f"BurstSettings_{style}"
    s.count = count
    s.frame_start = start_frame
    s.frame_end = start_frame + 3
    s.lifetime = lifetime_frames
    s.lifetime_random = 0.3
    s.emit_from = "VERT"
    s.use_emit_random = True
    s.normal_factor = 3.0 if style == "sparkle" else 2.0
    s.tangent_factor = 0.5
    s.factor_random = 1.5
    s.physics_type = "NEWTON"
    s.use_rotations = True
    s.rotation_mode = "GLOB_Z"
    s.angular_velocity_mode = "RAND"
    s.angular_velocity_factor = 5.0
    s.use_size_deflect = True
    s.particle_size = 0.03 if style == "sparkle" else 0.05
    s.size_random = 0.5
    s.use_dynamic_rotation = True

    # Render as halo/object
    s.render_type = "HALO"

    # Add particle material
    mat = bpy.data.materials.new(name=f"BurstMat_{style}")
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    output = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = color
    emission.inputs["Strength"].default_value = 4.0
    links.new(emission.outputs["Emission"], output.inputs["Surface"])

    if emitter.data.materials:
        emitter.data.materials[0] = mat
    else:
        emitter.data.materials.append(mat)

    return emitter


def add_confetti_burst(origin=(0, 0, 2), start_frame=1, count=400,
                        colors=None) -> bpy.types.Object:
    if colors is None:
        colors = [
            (1.0, 0.2, 0.2, 1.0),
            (0.2, 0.8, 0.2, 1.0),
            (0.2, 0.4, 1.0, 1.0),
            (1.0, 0.9, 0.0, 1.0),
            (1.0, 0.4, 0.0, 1.0),
        ]

    bpy.ops.mesh.primitive_plane_add(size=0.5, location=origin)
    emitter = bpy.context.active_object
    emitter.name = "ConfettiEmitter"
    emitter.scale = (0.1, 0.1, 0.1)

    bpy.context.view_layer.objects.active = emitter
    bpy.ops.object.particle_system_add()

    psys = emitter.particle_systems[0]
    s = psys.settings
    s.name = "ConfettiSettings"
    s.count = count
    s.frame_start = start_frame
    s.frame_end = start_frame + 5
    s.lifetime = 90
    s.lifetime_random = 0.4
    s.emit_from = "FACE"
    s.use_emit_random = True
    s.normal_factor = 4.0
    s.random_factor = 2.0
    s.physics_type = "NEWTON"
    s.use_rotations = True
    s.rotation_mode = "RAND"
    s.angular_velocity_mode = "RAND"
    s.angular_velocity_factor = 8.0
    s.particle_size = 0.08
    s.size_random = 0.3
    s.render_type = "OBJECT"

    # Create small plane as confetti piece
    bpy.ops.mesh.primitive_plane_add(size=0.1, location=(100, 100, 100))
    confetti_piece = bpy.context.active_object
    confetti_piece.name = "ConfettiPiece"

    # Assign random color material
    for i, color in enumerate(colors):
        mat = bpy.data.materials.new(name=f"ConfettiMat_{i}")
        mat.use_nodes = True
        mat.node_tree.nodes.clear()
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        output = nodes.new("ShaderNodeOutputMaterial")
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Base Color"].default_value = color
        links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
        confetti_piece.data.materials.append(mat)

    s.render_type = "OBJECT"
    s.instance_object = confetti_piece

    return emitter


def add_sparkle_trail(path_obj=None, origin=(0, 0, 0), start_frame=1,
                       end_frame=90, count=200) -> bpy.types.Object:
    if path_obj is None:
        bpy.ops.curve.primitive_bezier_curve_add(location=origin)
        path_obj = bpy.context.active_object
        path_obj.name = "SparklePath"

    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.02, location=origin,
                                           subdivisions=1)
    emitter = bpy.context.active_object
    emitter.name = "SparkleTrailEmitter"

    bpy.context.view_layer.objects.active = emitter
    bpy.ops.object.particle_system_add()

    psys = emitter.particle_systems[0]
    s = psys.settings
    s.count = count
    s.frame_start = start_frame
    s.frame_end = end_frame
    s.lifetime = 20
    s.lifetime_random = 0.5
    s.emit_from = "VERT"
    s.normal_factor = 0.5
    s.factor_random = 1.0
    s.physics_type = "NEWTON"
    s.particle_size = 0.02
    s.size_random = 0.8
    s.render_type = "HALO"

    mat = bpy.data.materials.new("SparkleMat")
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    output = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (1.0, 0.9, 0.5, 1.0)
    emission.inputs["Strength"].default_value = 6.0
    links.new(emission.outputs["Emission"], output.inputs["Surface"])

    if emitter.data.materials:
        emitter.data.materials[0] = mat
    else:
        emitter.data.materials.append(mat)

    return emitter
