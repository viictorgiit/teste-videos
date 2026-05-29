from dataclasses import dataclass


@dataclass
class StyleConfig:
    name: str
    primary_material: str
    bg_color: tuple
    accent_color: tuple
    compositor_preset: str
    use_bloom: bool
    use_lens_distortion: bool
    vignette_strength: float
    camera_animation: str
    dof_fstop: float
    text_anim: str
    key_light_color: tuple = (1.0, 0.95, 0.9, 1.0)
    fill_light_color: tuple = (0.9, 0.95, 1.0, 1.0)
    rim_light_color: tuple = (0.8, 0.8, 1.0, 1.0)
    particle_color: tuple = (1.0, 0.9, 0.3, 1.0)


STYLES: dict[str, StyleConfig] = {
    "neon": StyleConfig(
        name="neon",
        primary_material="neon",
        bg_color=(0.005, 0.005, 0.03, 1.0),
        accent_color=(0.0, 1.0, 0.8, 1.0),
        compositor_preset="neon",
        use_bloom=True,
        use_lens_distortion=True,
        vignette_strength=0.5,
        camera_animation="push_in",
        dof_fstop=1.4,
        text_anim="fly_in",
        key_light_color=(0.0, 0.8, 1.0, 1.0),
        fill_light_color=(1.0, 0.0, 0.8, 1.0),
        rim_light_color=(0.0, 1.0, 0.5, 1.0),
        particle_color=(0.0, 1.0, 0.8, 1.0),
    ),
    "cinematic": StyleConfig(
        name="cinematic",
        primary_material="metal",
        bg_color=(0.015, 0.015, 0.015, 1.0),
        accent_color=(1.0, 0.6, 0.1, 1.0),
        compositor_preset="cinematic",
        use_bloom=False,
        use_lens_distortion=True,
        vignette_strength=0.4,
        camera_animation="dolly",
        dof_fstop=2.0,
        text_anim="scale_in",
        key_light_color=(1.0, 0.92, 0.82, 1.0),
        fill_light_color=(0.6, 0.7, 1.0, 1.0),
        rim_light_color=(1.0, 0.7, 0.3, 1.0),
        particle_color=(1.0, 0.8, 0.3, 1.0),
    ),
    "holographic": StyleConfig(
        name="holographic",
        primary_material="holographic",
        bg_color=(0.0, 0.0, 0.0, 1.0),
        accent_color=(0.5, 0.0, 1.0, 1.0),
        compositor_preset="holographic",
        use_bloom=True,
        use_lens_distortion=False,
        vignette_strength=0.3,
        camera_animation="orbit",
        dof_fstop=2.8,
        text_anim="typewriter",
        key_light_color=(0.5, 0.0, 1.0, 1.0),
        fill_light_color=(0.0, 0.8, 1.0, 1.0),
        rim_light_color=(1.0, 0.0, 0.5, 1.0),
        particle_color=(0.5, 0.0, 1.0, 1.0),
    ),
    "clean": StyleConfig(
        name="clean",
        primary_material="glass",
        bg_color=(0.95, 0.95, 0.95, 1.0),
        accent_color=(0.1, 0.4, 0.9, 1.0),
        compositor_preset="clean",
        use_bloom=False,
        use_lens_distortion=False,
        vignette_strength=0.15,
        camera_animation="static",
        dof_fstop=5.6,
        text_anim="scale_in",
        key_light_color=(1.0, 1.0, 1.0, 1.0),
        fill_light_color=(0.9, 0.95, 1.0, 1.0),
        rim_light_color=(1.0, 1.0, 1.0, 1.0),
        particle_color=(0.1, 0.4, 0.9, 1.0),
    ),
    "lo-fi": StyleConfig(
        name="lo-fi",
        primary_material="flat",
        bg_color=(0.87, 0.82, 0.72, 1.0),
        accent_color=(0.8, 0.3, 0.2, 1.0),
        compositor_preset="lo-fi",
        use_bloom=False,
        use_lens_distortion=True,
        vignette_strength=0.6,
        camera_animation="dolly",
        dof_fstop=4.0,
        text_anim="fly_in",
        key_light_color=(1.0, 0.9, 0.7, 1.0),
        fill_light_color=(1.0, 0.8, 0.6, 1.0),
        rim_light_color=(0.9, 0.7, 0.5, 1.0),
        particle_color=(0.8, 0.3, 0.2, 1.0),
    ),
}


class StyleRegistry:
    @staticmethod
    def get(name: str) -> StyleConfig:
        if name not in STYLES:
            raise ValueError(
                f"Unknown style '{name}'. Available: {list(STYLES.keys())}"
            )
        return STYLES[name]

    @staticmethod
    def list_styles() -> list[str]:
        return list(STYLES.keys())
