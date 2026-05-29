import bpy
from blendpipe.compositor import node_graph, color_grade, bloom, lens_fx


def apply_style_compositor(style: str, scene=None):
    if scene is None:
        scene = bpy.context.scene

    tree, rl, comp, viewer = node_graph.build_base_compositor(scene)
    links = tree.links

    current = rl.outputs["Image"]
    x = 0

    # Color grade (always applied)
    current = color_grade.add_cinematic_grade(
        tree, links, current, style=style, x=x, y=300
    )
    x += 500

    # Style-specific effects
    if style == "neon":
        current = bloom.add_bloom(
            tree, links, current,
            threshold=0.5, size=8, strength=0.85, x=x, y=300
        )
        x += 300
        current = bloom.add_fog_glow(
            tree, links, current,
            threshold=0.3, size=6, strength=0.4, x=x, y=300
        )
        x += 300
        current = lens_fx.add_lens_distortion(
            tree, links, current,
            distort=0.04, dispersion=0.01, x=x, y=300
        )
        x += 300
        current = lens_fx.add_chromatic_aberration(
            tree, links, current,
            shift_r=2, shift_b=-2, x=x, y=300
        )
        x += 300
        current = lens_fx.add_vignette(
            tree, links, current, strength=0.5, x=x, y=300
        )
        x += 300

    elif style == "cinematic":
        current = bloom.add_streaks(
            tree, links, current,
            threshold=0.95, streaks=4, strength=0.15, x=x, y=300
        )
        x += 300
        current = lens_fx.add_lens_distortion(
            tree, links, current,
            distort=0.02, dispersion=0.004, x=x, y=300
        )
        x += 300
        current = color_grade.add_rgb_curves(
            tree, links, current, x=x, y=300, s_curve=True
        )
        x += 300
        current = lens_fx.add_vignette(
            tree, links, current, strength=0.4, x=x, y=300
        )
        x += 300

    elif style == "holographic":
        current = bloom.add_bloom(
            tree, links, current,
            threshold=0.4, size=9, strength=0.7, x=x, y=300
        )
        x += 300
        current = bloom.add_streaks(
            tree, links, current,
            threshold=0.85, streaks=6, strength=0.2, x=x, y=300
        )
        x += 300
        current = lens_fx.add_chromatic_aberration(
            tree, links, current,
            shift_r=4, shift_b=-4, x=x, y=300
        )
        x += 300
        current = lens_fx.add_vignette(
            tree, links, current, strength=0.3, x=x, y=300
        )
        x += 300

    elif style == "lo-fi":
        current = lens_fx.add_lens_distortion(
            tree, links, current,
            distort=0.08, dispersion=0.015, x=x, y=300
        )
        x += 300
        current = lens_fx.add_chromatic_aberration(
            tree, links, current,
            shift_r=5, shift_b=-5, x=x, y=300
        )
        x += 300
        current = lens_fx.add_vignette(
            tree, links, current, strength=0.6, x=x, y=300
        )
        x += 300

    elif style == "clean":
        current = lens_fx.add_sharpen(
            tree, links, current, amount=0.2, x=x, y=300
        )
        x += 300
        current = lens_fx.add_vignette(
            tree, links, current, strength=0.15, x=x, y=300
        )
        x += 300

    # Always connect to composite output
    if comp is not None:
        comp_input = comp.inputs.get("Image") or comp.inputs[0]
        links.new(current, comp_input)
    if viewer is not None:
        viewer_input = viewer.inputs.get("Image") or viewer.inputs[0]
        links.new(current, viewer_input)

    return tree
