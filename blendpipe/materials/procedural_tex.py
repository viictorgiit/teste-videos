import bpy


def make_noise_material(color1=(0.0, 0.0, 0.0, 1.0), color2=(1.0, 1.0, 1.0, 1.0),
                         scale=5.0, detail=8.0, roughness=0.6,
                         name="NoiseMat") -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.node_tree.nodes.clear()

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    noise = nodes.new("ShaderNodeTexNoise")
    ramp = nodes.new("ShaderNodeValToRGB")

    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = detail
    noise.inputs["Roughness"].default_value = roughness

    ramp.color_ramp.elements[0].color = color1
    ramp.color_ramp.elements[1].color = color2

    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat


def make_voronoi_material(color1=(0.0, 0.05, 0.2, 1.0), color2=(0.0, 0.8, 1.0, 1.0),
                           scale=8.0, emission_strength=2.0,
                           name="VoronoiMat") -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.node_tree.nodes.clear()

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    voronoi = nodes.new("ShaderNodeTexVoronoi")
    ramp = nodes.new("ShaderNodeValToRGB")

    voronoi.inputs["Scale"].default_value = scale
    ramp.color_ramp.elements[0].color = color1
    ramp.color_ramp.elements[1].color = color2
    emission.inputs["Strength"].default_value = emission_strength

    links.new(voronoi.outputs["Distance"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], emission.inputs["Color"])
    links.new(emission.outputs["Emission"], output.inputs["Surface"])
    return mat


def make_wave_material(color1=(0.05, 0.0, 0.2, 1.0), color2=(0.5, 0.0, 1.0, 1.0),
                        scale=5.0, distortion=2.0, name="WaveMat") -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.node_tree.nodes.clear()

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = nodes.new("ShaderNodeOutputMaterial")
    emission = nodes.new("ShaderNodeEmission")
    wave = nodes.new("ShaderNodeTexWave")
    ramp = nodes.new("ShaderNodeValToRGB")

    wave.inputs["Scale"].default_value = scale
    wave.inputs["Distortion"].default_value = distortion
    wave.wave_type = "BANDS"
    ramp.color_ramp.elements[0].color = color1
    ramp.color_ramp.elements[1].color = color2
    emission.inputs["Strength"].default_value = 1.5

    links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], emission.inputs["Color"])
    links.new(emission.outputs["Emission"], output.inputs["Surface"])
    return mat


def make_gradient_material(color1=(0.0, 0.0, 0.5, 1.0), color2=(0.0, 0.5, 1.0, 1.0),
                            gradient_type="LINEAR", name="GradientMat") -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.node_tree.nodes.clear()

    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    gradient = nodes.new("ShaderNodeTexGradient")
    ramp = nodes.new("ShaderNodeValToRGB")
    tex_coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")

    gradient.gradient_type = gradient_type
    ramp.color_ramp.elements[0].color = color1
    ramp.color_ramp.elements[1].color = color2

    links.new(tex_coord.outputs["Generated"], mapping.inputs["Vector"])
    links.new(mapping.outputs["Vector"], gradient.inputs["Vector"])
    links.new(gradient.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat
