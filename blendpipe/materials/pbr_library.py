import bpy


def _base_mat(name: str) -> bpy.types.Material:
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    mat.node_tree.nodes.clear()
    return mat


def _output_node(mat):
    node = mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
    node.location = (400, 300)
    return node


def make_glass_material(roughness=0.0, ior=1.45, color=(1.0, 1.0, 1.0, 1.0),
                         name="Glass_PBR") -> bpy.types.Material:
    mat = _base_mat(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = _output_node(mat)
    bsdf = nodes.new("ShaderNodeBsdfGlass")
    bsdf.location = (0, 300)
    bsdf.inputs["Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["IOR"].default_value = ior
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])

    mat.blend_method = "BLEND"
    mat.use_screen_refraction = True
    return mat


def make_metal_material(color=(0.8, 0.6, 0.1, 1.0), roughness=0.1,
                         anisotropy=0.0, name="Metal_PBR") -> bpy.types.Material:
    mat = _base_mat(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = _output_node(mat)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 300)
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = roughness
    try:
        bsdf.inputs["Anisotropic"].default_value = anisotropy
    except KeyError:
        pass
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat


def make_neon_material(color=(0.0, 1.0, 0.8, 1.0), strength=5.0,
                        name="Neon_Emission") -> bpy.types.Material:
    mat = _base_mat(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = _output_node(mat)
    emission = nodes.new("ShaderNodeEmission")
    emission.location = (0, 300)
    emission.inputs["Color"].default_value = color
    emission.inputs["Strength"].default_value = strength
    links.new(emission.outputs["Emission"], output.inputs["Surface"])
    return mat


def make_holographic_material(name="Holographic") -> bpy.types.Material:
    mat = _base_mat(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = _output_node(mat)
    output.location = (700, 300)

    mix = nodes.new("ShaderNodeMixShader")
    mix.location = (500, 300)

    layer_weight = nodes.new("ShaderNodeLayerWeight")
    layer_weight.location = (-300, 400)
    layer_weight.inputs["Blend"].default_value = 0.4

    color_ramp = nodes.new("ShaderNodeValToRGB")
    color_ramp.location = (-100, 450)
    cr = color_ramp.color_ramp
    cr.interpolation = "LINEAR"
    cr.elements[0].color = (1, 0, 0, 1)
    cr.elements[1].color = (0, 0, 1, 1)
    mid1 = cr.elements.new(0.25)
    mid1.color = (1, 0.5, 0, 1)
    mid2 = cr.elements.new(0.5)
    mid2.color = (0, 1, 0, 1)
    mid3 = cr.elements.new(0.75)
    mid3.color = (0, 1, 1, 1)

    emission = nodes.new("ShaderNodeEmission")
    emission.location = (200, 450)
    emission.inputs["Strength"].default_value = 2.0

    glass = nodes.new("ShaderNodeBsdfGlass")
    glass.location = (200, 150)
    glass.inputs["Roughness"].default_value = 0.0

    links.new(layer_weight.outputs["Facing"], color_ramp.inputs["Fac"])
    links.new(color_ramp.outputs["Color"], emission.inputs["Color"])
    links.new(emission.outputs["Emission"], mix.inputs[1])
    links.new(glass.outputs["BSDF"], mix.inputs[2])
    links.new(layer_weight.outputs["Facing"], mix.inputs["Fac"])
    links.new(mix.outputs["Shader"], output.inputs["Surface"])

    mat.blend_method = "BLEND"
    return mat


def make_flat_material(color=(0.8, 0.6, 0.4, 1.0), name="Flat") -> bpy.types.Material:
    mat = _base_mat(name)
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links

    output = _output_node(mat)
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (0, 300)
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.9
    bsdf.inputs["Specular IOR Level"].default_value = 0.0 if "Specular IOR Level" in bsdf.inputs else None
    try:
        bsdf.inputs["Specular IOR Level"].default_value = 0.0
    except KeyError:
        try:
            bsdf.inputs["Specular"].default_value = 0.0
        except KeyError:
            pass
    links.new(bsdf.outputs["BSDF"], output.inputs["Surface"])
    return mat


def make_chrome_material(name="Chrome") -> bpy.types.Material:
    return make_metal_material(
        color=(0.9, 0.9, 0.9, 1.0), roughness=0.05, name=name
    )


def make_matte_material(color=(0.2, 0.2, 0.2, 1.0), name="Matte") -> bpy.types.Material:
    return make_metal_material(color=color, roughness=0.8, name=name)


MATERIAL_BUILDERS = {
    "glass": make_glass_material,
    "metal": make_metal_material,
    "neon": make_neon_material,
    "holographic": make_holographic_material,
    "flat": make_flat_material,
    "chrome": make_chrome_material,
    "matte": make_matte_material,
}


def get_material(name: str) -> bpy.types.Material:
    if name not in MATERIAL_BUILDERS:
        raise ValueError(f"Unknown material '{name}'. Available: {list(MATERIAL_BUILDERS)}")
    return MATERIAL_BUILDERS[name]()


def apply_material(obj, material: bpy.types.Material):
    if obj.data.materials:
        obj.data.materials[0] = material
    else:
        obj.data.materials.append(material)
