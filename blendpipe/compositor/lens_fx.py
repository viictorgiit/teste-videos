import bpy


def add_lens_distortion(tree, links, input_socket,
                         distort=0.05, dispersion=0.008, x=0, y=0):
    lens_dist = tree.nodes.new("CompositorNodeLensdist")
    lens_dist.location = (x, y)
    links.new(input_socket, lens_dist.inputs[0])

    # Blender 5.0: socket "Distortion" (index 2), "Dispersion" (index 3)
    # Legacy: inputs["Distort"], inputs["Dispersion"]
    for dist_name in ("Distortion", "Distort"):
        try:
            lens_dist.inputs[dist_name].default_value = distort
            break
        except KeyError:
            pass

    for disp_name in ("Dispersion",):
        try:
            lens_dist.inputs[disp_name].default_value = dispersion
            break
        except KeyError:
            pass

    return lens_dist.outputs["Image"]


def add_vignette(tree, links, input_socket, strength=0.4, x=0, y=0):
    """
    Vignette using EllipseMask → Blur → Invert → ColorCorrection(mask-driven Gain).
    Works in both Blender 5.0 and legacy versions.
    """
    # Ellipse mask (bright center)
    mask = tree.nodes.new("CompositorNodeEllipseMask")
    mask.location = (x - 500, y - 200)

    # Set ellipse size — Blender 5.0 uses "Size" vector socket
    if "Size" in [s.name for s in mask.inputs]:
        mask.inputs["Size"].default_value = (0.75, 0.75)
    else:
        # Legacy: width/height attributes
        try:
            mask.width = 0.75
            mask.height = 0.75
        except AttributeError:
            pass

    # Blur to soften edge
    blur = tree.nodes.new("CompositorNodeBlur")
    blur.location = (x - 300, y - 200)

    if "Size" in [s.name for s in blur.inputs]:
        # Blender 5.0: Size vector socket
        blur.inputs["Size"].default_value = (150.0, 150.0)
    else:
        # Legacy
        try:
            blur.filter_type = "GAUSS"
            blur.size_x = 150
            blur.size_y = 150
            blur.use_relative = False
        except AttributeError:
            pass

    links.new(mask.outputs[0], blur.inputs["Image"])

    # Invert: bright center → dark edges
    invert = tree.nodes.new("CompositorNodeInvert")
    invert.location = (x - 100, y - 200)
    links.new(blur.outputs["Image"], invert.inputs["Color"])

    # ColorCorrection: use inverted mask to darken edges
    # Mask input drives how much correction is applied
    cc = tree.nodes.new("CompositorNodeColorCorrection")
    cc.location = (x + 100, y)

    # Set Gain to darken (values < 1.0 darken)
    darken_gain = 1.0 - strength
    # ColorCorrection has multiple Gain inputs (Master, Highlights, Midtones, Shadows)
    # Master Gain is input at index 4
    try:
        cc.inputs[4].default_value = darken_gain
    except IndexError:
        pass

    links.new(input_socket, cc.inputs[0])          # Image
    links.new(invert.outputs["Color"], cc.inputs[1])  # Mask

    return cc.outputs[0]


def add_chromatic_aberration(tree, links, input_socket,
                              shift_r=3, shift_b=-3, x=0, y=0):
    """Chromatic aberration by shifting R and B channels."""
    # Separate into R, G, B
    sep = tree.nodes.new("CompositorNodeSeparateColor")
    sep.location = (x - 300, y)
    links.new(input_socket, sep.inputs[0])

    # Translate red channel
    translate_r = tree.nodes.new("CompositorNodeTranslate")
    translate_r.inputs["X"].default_value = shift_r
    translate_r.inputs["Y"].default_value = 0
    translate_r.location = (x - 100, y + 150)
    links.new(sep.outputs["Red"], translate_r.inputs["Image"])

    # Translate blue channel
    translate_b = tree.nodes.new("CompositorNodeTranslate")
    translate_b.inputs["X"].default_value = shift_b
    translate_b.inputs["Y"].default_value = 0
    translate_b.location = (x - 100, y - 150)
    links.new(sep.outputs["Blue"], translate_b.inputs["Image"])

    # Recombine
    combine = tree.nodes.new("CompositorNodeCombineColor")
    combine.location = (x + 100, y)
    links.new(translate_r.outputs["Image"], combine.inputs["Red"])
    links.new(sep.outputs["Green"], combine.inputs["Green"])
    links.new(translate_b.outputs["Image"], combine.inputs["Blue"])
    links.new(sep.outputs["Alpha"], combine.inputs["Alpha"])

    return combine.outputs["Image"]


def add_sharpen(tree, links, input_socket, amount=0.3, x=0, y=0):
    sharpen = tree.nodes.new("CompositorNodeFilter")
    sharpen.location = (x, y)

    if "Fac" in [s.name for s in sharpen.inputs]:
        sharpen.inputs["Fac"].default_value = amount
    elif "Factor" in [s.name for s in sharpen.inputs]:
        sharpen.inputs["Factor"].default_value = amount

    # Blender 5.0: Type is a socket menu; legacy: filter_type attribute
    if "Type" in [s.name for s in sharpen.inputs]:
        try:
            sharpen.inputs["Type"].default_value = "Sharpen"
        except Exception:
            pass
    else:
        try:
            sharpen.filter_type = "SHARPEN"
        except AttributeError:
            pass

    links.new(input_socket, sharpen.inputs["Image"])
    return sharpen.outputs["Image"]
