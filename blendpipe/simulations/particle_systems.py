import bpy


def add_dust_system(emitter_obj, start_frame=1, end_frame=90,
                     count=150, gravity_factor=0.3) -> bpy.types.ParticleSystem:
    bpy.context.view_layer.objects.active = emitter_obj
    bpy.ops.object.particle_system_add()

    psys = emitter_obj.particle_systems[-1]
    s = psys.settings
    s.name = "DustSystem"
    s.count = count
    s.frame_start = start_frame
    s.frame_end = end_frame
    s.lifetime = 120
    s.lifetime_random = 0.6
    s.emit_from = "VOLUME"
    s.use_emit_random = True
    s.normal_factor = 0.1
    s.random_factor = 0.5
    s.physics_type = "NEWTON"
    s.particle_size = 0.02
    s.size_random = 0.9
    s.render_type = "HALO"

    bpy.ops.object.effector_add(type="FORCE", location=(0, 0, 2))
    wind = bpy.context.active_object
    wind.name = "DustWind"
    wind.field.type = "WIND"
    wind.field.strength = 0.5
    wind.field.noise = 2.0

    return psys


def add_smoke_emitter(location=(0, 0, 0), start_frame=1, end_frame=90):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=location)
    emitter = bpy.context.active_object
    emitter.name = "SmokeEmitter"

    bpy.context.view_layer.objects.active = emitter
    bpy.ops.object.modifier_add(type="FLUID")
    emitter.modifiers["Fluid"].fluid_type = "FLOW"
    flow = emitter.modifiers["Fluid"].flow_settings
    flow.flow_type = "SMOKE"
    flow.flow_behavior = "INFLOW"
    flow.temperature = 0.5

    # Domain
    bpy.ops.mesh.primitive_cube_add(size=4, location=location)
    domain = bpy.context.active_object
    domain.name = "SmokeDomain"
    bpy.ops.object.modifier_add(type="FLUID")
    domain.modifiers["Fluid"].fluid_type = "DOMAIN"
    dom = domain.modifiers["Fluid"].domain_settings
    dom.domain_type = "GAS"
    dom.resolution_max = 64
    dom.cache_directory = "//cache/smoke"
    dom.cache_type = "ALL"

    return emitter, domain


def add_fire_emitter(location=(0, 0, 0), start_frame=1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=location)
    emitter = bpy.context.active_object
    emitter.name = "FireEmitter"

    bpy.context.view_layer.objects.active = emitter
    bpy.ops.object.modifier_add(type="FLUID")
    emitter.modifiers["Fluid"].fluid_type = "FLOW"
    flow = emitter.modifiers["Fluid"].flow_settings
    flow.flow_type = "FIRE"
    flow.flow_behavior = "INFLOW"
    flow.fuel_amount = 1.0
    flow.temperature = 1.0

    bpy.ops.mesh.primitive_cube_add(size=3, location=location)
    domain = bpy.context.active_object
    domain.name = "FireDomain"
    bpy.ops.object.modifier_add(type="FLUID")
    domain.modifiers["Fluid"].fluid_type = "DOMAIN"
    dom = domain.modifiers["Fluid"].domain_settings
    dom.domain_type = "GAS"
    dom.resolution_max = 64
    dom.use_noise = True
    dom.cache_directory = "//cache/fire"
    dom.cache_type = "ALL"

    return emitter, domain


def add_rain_system(emitter_obj, start_frame=1, end_frame=90,
                     count=500) -> bpy.types.ParticleSystem:
    bpy.context.view_layer.objects.active = emitter_obj
    bpy.ops.object.particle_system_add()

    psys = emitter_obj.particle_systems[-1]
    s = psys.settings
    s.name = "RainSystem"
    s.count = count
    s.frame_start = start_frame
    s.frame_end = end_frame
    s.lifetime = 50
    s.lifetime_random = 0.2
    s.emit_from = "FACE"
    s.normal_factor = -8.0
    s.random_factor = 0.3
    s.physics_type = "NEWTON"
    s.particle_size = 0.01
    s.size_random = 0.3
    s.render_type = "LINE"

    bpy.ops.object.effector_add(type="FORCE", location=(0, 0, 0))
    gravity_field = bpy.context.active_object
    gravity_field.field.type = "GRAVITY"
    gravity_field.field.strength = 9.8

    return psys
