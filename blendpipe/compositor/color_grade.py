import bpy

STYLE_PARAMS = {
    "cinematic": {
        "lift":  (0.95, 1.0, 1.05, 1.0),
        "gamma": (1.0, 1.0, 1.0, 1.0),
        "gain":  (1.08, 1.0, 0.92, 1.0),
        "saturation": 1.15,
        "brightness": 0.0,
        "contrast": 0.05,
    },
    "neon": {
        "lift":  (0.9, 1.0, 1.1, 1.0),
        "gamma": (0.9, 1.0, 1.1, 1.0),
        "gain":  (1.0, 0.9, 1.1, 1.0),
        "saturation": 1.5,
        "brightness": 0.0,
        "contrast": 0.1,
    },
    "lo-fi": {
        "lift":  (1.05, 1.0, 0.95, 1.0),
        "gamma": (0.95, 0.95, 0.9, 1.0),
        "gain":  (1.1, 1.05, 0.95, 1.0),
        "saturation": 0.7,
        "brightness": -0.05,
        "contrast": 0.08,
    },
    "clean": {
        "lift":  (1.0, 1.0, 1.0, 1.0),
        "gamma": (1.0, 1.0, 1.0, 1.0),
        "gain":  (0.98, 1.0, 1.02, 1.0),
        "saturation": 1.0,
        "brightness": 0.0,
        "contrast": 0.0,
    },
    "holographic": {
        "lift":  (0.85, 1.0, 1.15, 1.0),
        "gamma": (0.9, 0.95, 1.1, 1.0),
        "gain":  (0.95, 0.9, 1.1, 1.0),
        "saturation": 1.6,
        "brightness": 0.02,
        "contrast": 0.12,
    },
}


def _set_color_balance(cb, lift, gamma, gain):
    """Set ColorBalance node values — handles both Blender 4.x and 5.0 APIs."""
    # Blender 5.0: socket-based API
    # Inputs: [0]=Image, [1]=Factor, [2]=Type(menu), [3]=Lift(val),
    #         [4]=Lift(color), [5]=Gamma(val), [6]=Gamma(color),
    #         [7]=Gain(val), [8]=Gain(color), ...
    if len(cb.inputs) > 8:
        try:
            cb.inputs[4].default_value = lift
            cb.inputs[6].default_value = gamma
            cb.inputs[8].default_value = gain
            return
        except Exception:
            pass
    # Blender 4.x: attribute-based API
    try:
        cb.correction_method = "LIFT_GAMMA_GAIN"
        cb.lift = lift
        cb.gamma = gamma
        cb.gain = gain
    except AttributeError:
        pass


def add_cinematic_grade(tree, links, input_socket, style="cinematic", x=0, y=0):
    params = STYLE_PARAMS.get(style, STYLE_PARAMS["clean"])

    cb = tree.nodes.new("CompositorNodeColorBalance")
    cb.location = (x, y)
    _set_color_balance(cb, params["lift"], params["gamma"], params["gain"])
    links.new(input_socket, cb.inputs[0])

    hue_sat = tree.nodes.new("CompositorNodeHueSat")
    hue_sat.inputs["Saturation"].default_value = params["saturation"]
    hue_sat.inputs["Hue"].default_value = 0.5
    hue_sat.inputs["Value"].default_value = 1.0
    hue_sat.location = (x + 200, y)
    links.new(cb.outputs[0], hue_sat.inputs["Image"])

    bright_contrast = tree.nodes.new("CompositorNodeBrightContrast")
    # Blender 5.0: "Brightness" / "Contrast"; legacy: "Bright" / "Contrast"
    for bright_name in ("Brightness", "Bright"):
        try:
            bright_contrast.inputs[bright_name].default_value = params["brightness"]
            break
        except KeyError:
            pass
    bright_contrast.inputs["Contrast"].default_value = params["contrast"]
    bright_contrast.location = (x + 400, y)
    links.new(hue_sat.outputs["Image"], bright_contrast.inputs["Image"])

    return bright_contrast.outputs["Image"]


def add_rgb_curves(tree, links, input_socket, x=0, y=0, s_curve=True):
    curves = tree.nodes.new("CompositorNodeCurveRGB")
    curves.location = (x, y)

    if s_curve:
        master = curves.mapping.curves[3]
        master.points.new(0.25, 0.22)
        master.points.new(0.75, 0.78)
        curves.mapping.update()

    links.new(input_socket, curves.inputs["Image"])
    return curves.outputs["Image"]


def add_gamma(tree, links, input_socket, gamma=1.1, x=0, y=0):
    node = tree.nodes.new("CompositorNodeGamma")
    node.inputs["Gamma"].default_value = gamma
    node.location = (x, y)
    links.new(input_socket, node.inputs["Image"])
    return node.outputs["Image"]
