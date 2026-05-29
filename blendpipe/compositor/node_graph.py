import bpy
import warnings


def enable_compositor(scene=None):
    """
    Returns a CompositorNodeTree for the scene.
    Blender 5.0: compositor uses a node group assigned to scene.compositing_node_group.
    Legacy (< 5.0): scene.use_nodes = True, scene.node_tree.
    """
    if scene is None:
        scene = bpy.context.scene

    # Try Blender 5.0 API first
    if hasattr(scene, "compositing_node_group"):
        ng = bpy.data.node_groups.new("Compositor", "CompositorNodeTree")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            scene.compositing_node_group = ng
        return ng

    # Legacy Blender < 5.0
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        scene.use_nodes = True
    tree = scene.node_tree
    tree.nodes.clear()
    return tree


def get_render_layers_node(tree, x=-400, y=300):
    rl = tree.nodes.new("CompositorNodeRLayers")
    rl.location = (x, y)
    return rl


def get_composite_node(tree, x=800, y=300):
    """
    Returns the final output node.
    Blender 5.0: CompositorNodeConvertToDisplay (replaces CompositorNodeComposite).
    Legacy: CompositorNodeComposite.
    """
    for node_type in ("CompositorNodeConvertToDisplay", "CompositorNodeComposite"):
        try:
            node = tree.nodes.new(node_type)
            node.location = (x, y)
            return node
        except RuntimeError:
            continue
    return None


def get_viewer_node(tree, x=800, y=0):
    try:
        viewer = tree.nodes.new("CompositorNodeViewer")
        viewer.location = (x, y)
        return viewer
    except RuntimeError:
        return None


def add_mix_node(tree, blend_type="MIX", fac=1.0, x=0, y=0):
    mix = tree.nodes.new("CompositorNodeMixRGB")
    mix.blend_type = blend_type
    mix.inputs["Fac"].default_value = fac
    mix.location = (x, y)
    return mix


def add_alpha_over_node(tree, fac=1.0, x=0, y=0):
    alpha = tree.nodes.new("CompositorNodeAlphaOver")
    alpha.inputs["Fac"].default_value = fac
    alpha.location = (x, y)
    return alpha


def build_base_compositor(scene=None):
    """Returns (tree, render_layers_node, composite_node, viewer_node)."""
    tree = enable_compositor(scene)
    rl = get_render_layers_node(tree)
    comp = get_composite_node(tree)
    viewer = get_viewer_node(tree)
    return tree, rl, comp, viewer
