import bpy


def add_cloth_simulation(obj, quality=5, mass=0.3,
                          tension_stiffness=15.0,
                          compression_stiffness=15.0,
                          cache_path="//cache/cloth") -> bpy.types.Modifier:
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new("Cloth", "CLOTH")
    s = mod.settings
    s.quality = quality
    s.mass = mass
    s.tension_stiffness = tension_stiffness
    s.compression_stiffness = compression_stiffness
    s.shear_stiffness = 5.0
    s.bending_stiffness = 0.5
    s.air_damping = 1.0

    cache = mod.point_cache
    cache.filepath = cache_path
    cache.use_disk_cache = True
    return mod


def add_cloth_pinning(cloth_obj, pin_vertex_group="PinGroup"):
    vg = cloth_obj.vertex_groups.get(pin_vertex_group)
    if vg is None:
        vg = cloth_obj.vertex_groups.new(name=pin_vertex_group)
    mod = cloth_obj.modifiers.get("Cloth")
    if mod:
        mod.settings.vertex_group_mass = pin_vertex_group
    return vg


def add_fluid_simulation(domain_size=4.0, domain_location=(0, 0, 0),
                          resolution=64,
                          cache_path="//cache/fluid") -> tuple:
    # Domain
    bpy.ops.mesh.primitive_cube_add(size=domain_size, location=domain_location)
    domain = bpy.context.active_object
    domain.name = "FluidDomain"
    bpy.ops.object.modifier_add(type="FLUID")
    domain.modifiers["Fluid"].fluid_type = "DOMAIN"
    dom = domain.modifiers["Fluid"].domain_settings
    dom.domain_type = "LIQUID"
    dom.resolution_max = resolution
    dom.cache_directory = cache_path
    dom.cache_type = "ALL"
    dom.use_mesh = True
    dom.mesh_particle_radius = 1.5

    # Domain material - glass
    mat = bpy.data.materials.new("FluidMat")
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    output = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.2, 0.5, 1.0, 1.0)
    bsdf.inputs["Transmission Weight"].default_value = 0.95 \
        if "Transmission Weight" in bsdf.inputs else None
    try:
        bsdf.inputs["Transmission Weight"].default_value = 0.95
    except KeyError:
        try:
            bsdf.inputs["Transmission"].default_value = 0.95
        except KeyError:
            pass
    bsdf.inputs["Roughness"].default_value = 0.02
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    mat.blend_method = "BLEND"
    if domain.data.materials:
        domain.data.materials[0] = mat
    else:
        domain.data.materials.append(mat)

    # Inflow emitter
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3,
                                          location=(domain_location[0],
                                                    domain_location[1],
                                                    domain_location[2] + domain_size * 0.35))
    inflow = bpy.context.active_object
    inflow.name = "FluidInflow"
    bpy.ops.object.modifier_add(type="FLUID")
    inflow.modifiers["Fluid"].fluid_type = "FLOW"
    flow = inflow.modifiers["Fluid"].flow_settings
    flow.flow_type = "LIQUID"
    flow.flow_behavior = "INFLOW"
    flow.use_initial_velocity = True
    flow.velocity_normal = -2.0

    return domain, inflow


def add_rigid_body(obj, mass=1.0, friction=0.5, restitution=0.3,
                    collision_shape="CONVEX_HULL"):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.rigidbody.object_add()
    rb = obj.rigid_body
    rb.mass = mass
    rb.friction = friction
    rb.restitution = restitution
    rb.collision_shape = collision_shape
    return rb


def add_rigid_body_floor(location=(0, 0, -2)):
    bpy.ops.mesh.primitive_plane_add(size=20, location=location)
    floor = bpy.context.active_object
    floor.name = "PhysicsFloor"
    bpy.context.view_layer.objects.active = floor
    bpy.ops.rigidbody.object_add()
    floor.rigid_body.type = "PASSIVE"
    floor.rigid_body.collision_shape = "BOX"
    return floor
