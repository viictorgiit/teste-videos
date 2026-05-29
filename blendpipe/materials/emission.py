import bpy


def make_animated_emission(color=(0.0, 1.0, 0.8, 1.0),
                            base_strength=3.0,
                            peak_strength=8.0,
                            pulse_period_frames=30,
                            total_frames=90,
                            name="AnimatedEmission") -> bpy.types.Material:
    if name in bpy.data.materials:
        bpy.data.materials.remove(bpy.data.materials[name])

    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.node_tree.nodes.clear()

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = nodes.new("ShaderNodeOutputMaterial")
    output.location = (400, 300)

    emission = nodes.new("ShaderNodeEmission")
    emission.location = (0, 300)
    emission.inputs["Color"].default_value = color

    emission.inputs["Strength"].default_value = base_strength
    links.new(emission.outputs["Emission"], output.inputs["Surface"])

    # Animate strength: pulse between base and peak
    strength_input = emission.inputs["Strength"]
    frame = 1
    toggle = True
    while frame <= total_frames:
        strength_input.default_value = peak_strength if toggle else base_strength
        strength_input.keyframe_insert("default_value", frame=frame)
        toggle = not toggle
        frame += pulse_period_frames // 2

    return mat


def add_glow_to_object(obj, color=(0.0, 1.0, 0.8, 1.0), strength=5.0):
    mat = bpy.data.materials.new(name=f"Glow_{obj.name}")
    mat.use_nodes = True
    mat.node_tree.nodes.clear()

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = nodes.new("ShaderNodeOutputMaterial")
    mix = nodes.new("ShaderNodeMixShader")
    emission = nodes.new("ShaderNodeEmission")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    layer = nodes.new("ShaderNodeLayerWeight")

    emission.inputs["Color"].default_value = color
    emission.inputs["Strength"].default_value = strength
    layer.inputs["Blend"].default_value = 0.3

    links.new(layer.outputs["Facing"], mix.inputs["Fac"])
    links.new(emission.outputs["Emission"], mix.inputs[1])
    links.new(bsdf.outputs["BSDF"], mix.inputs[2])
    links.new(mix.outputs["Shader"], output.inputs["Surface"])

    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
    return mat
