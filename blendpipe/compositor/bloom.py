import bpy


def _add_glare(tree, links, input_socket, glare_type, x=0, y=0, **kwargs):
    """
    Unified glare node setup for Blender 5.0 (socket-based) and legacy (attribute-based).
    """
    glare = tree.nodes.new("CompositorNodeGlare")
    glare.location = (x, y)
    links.new(input_socket, glare.inputs[0])

    # Blender 5.0: socket-based API
    if "Type" in [s.name for s in glare.inputs]:
        glare.inputs["Type"].default_value = glare_type
        if "threshold" in kwargs:
            glare.inputs["Threshold"].default_value = kwargs["threshold"]
        if "strength" in kwargs:
            glare.inputs["Strength"].default_value = kwargs["strength"]
        if "size" in kwargs:
            glare.inputs["Size"].default_value = kwargs["size"]
        if "streaks" in kwargs:
            glare.inputs["Streaks"].default_value = kwargs["streaks"]
        if "fade" in kwargs:
            glare.inputs["Fade"].default_value = kwargs["fade"]
        try:
            glare.inputs["Quality"].default_value = "High"
        except Exception:
            pass
    else:
        # Legacy Blender: attribute-based API
        LEGACY_TYPE_MAP = {
            "Bloom": "BLOOM",
            "Streaks": "STREAKS",
            "Fog Glow": "FOG_GLOW",
            "Ghosts": "GHOSTS",
            "Simple Star": "SIMPLE_STAR",
        }
        try:
            glare.glare_type = LEGACY_TYPE_MAP.get(glare_type, glare_type)
        except Exception:
            pass
        if "threshold" in kwargs:
            glare.threshold = kwargs["threshold"]
        if "size" in kwargs:
            glare.size = kwargs["size"]
        if "strength" in kwargs:
            # Legacy: mix from -1 to 1, where 0=50/50
            glare.mix = kwargs["strength"] * 2 - 1.0
        if "streaks" in kwargs:
            try:
                glare.streaks = kwargs["streaks"]
            except Exception:
                pass
        try:
            glare.quality = "HIGH"
        except Exception:
            pass

    return glare.outputs[0]


def add_bloom(tree, links, input_socket,
              threshold=0.8, size=8.0, strength=0.5,
              x=0, y=0):
    return _add_glare(
        tree, links, input_socket, "Bloom", x=x, y=y,
        threshold=threshold, size=size, strength=strength,
    )


def add_streaks(tree, links, input_socket,
                threshold=0.9, streaks=4, angle_offset=0.0,
                strength=0.3, x=0, y=0):
    return _add_glare(
        tree, links, input_socket, "Streaks", x=x, y=y,
        threshold=threshold, streaks=streaks, strength=strength,
    )


def add_fog_glow(tree, links, input_socket,
                 threshold=0.7, size=8.0, strength=0.4, x=0, y=0):
    return _add_glare(
        tree, links, input_socket, "Fog Glow", x=x, y=y,
        threshold=threshold, size=size, strength=strength,
    )


def add_sun_beams(tree, links, input_socket,
                  threshold=0.8, strength=0.4, x=0, y=0):
    return _add_glare(
        tree, links, input_socket, "Sun Beams", x=x, y=y,
        threshold=threshold, strength=strength,
    )
