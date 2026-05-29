"""
Bake all physics simulations in the current .blend file.
Run via: blender --background scene.blend --python scripts/bake_sims.py

This must run inside the full Blender binary (not pip bpy) because
simulation baking requires the GPU/CPU physics solver context.
"""
import bpy


def bake_all_particle_systems():
    for obj in bpy.data.objects:
        for psys in obj.particle_systems:
            cache = psys.point_cache
            if not cache.is_baked:
                print(f"[BakeSims] Baking particle system '{psys.name}' on '{obj.name}'")
                try:
                    override = {"point_cache": cache}
                    bpy.ops.ptcache.bake(override, bake=True)
                except Exception as e:
                    print(f"[BakeSims] Warning: {e}")


def bake_all_cloth():
    for obj in bpy.data.objects:
        for mod in obj.modifiers:
            if mod.type == "CLOTH":
                cache = mod.point_cache
                if not cache.is_baked:
                    print(f"[BakeSims] Baking cloth on '{obj.name}'")
                    try:
                        bpy.context.view_layer.objects.active = obj
                        override = {"point_cache": cache}
                        bpy.ops.ptcache.bake(override, bake=True)
                    except Exception as e:
                        print(f"[BakeSims] Warning: {e}")


def bake_all_fluid():
    for obj in bpy.data.objects:
        for mod in obj.modifiers:
            if mod.type == "FLUID" and mod.fluid_type == "DOMAIN":
                print(f"[BakeSims] Baking fluid domain '{obj.name}'")
                try:
                    bpy.context.view_layer.objects.active = obj
                    bpy.ops.fluid.bake_all()
                except Exception as e:
                    print(f"[BakeSims] Warning: {e}")


def bake_all_rigid_bodies(scene=None):
    if scene is None:
        scene = bpy.context.scene
    if scene.rigidbody_world:
        cache = scene.rigidbody_world.point_cache
        if not cache.is_baked:
            print("[BakeSims] Baking rigid body world")
            try:
                bpy.ops.rigidbody.bake_to_keyframes(
                    frame_start=scene.frame_start,
                    frame_end=scene.frame_end,
                    step=1,
                )
            except Exception as e:
                print(f"[BakeSims] Warning: {e}")


if __name__ == "__main__":
    print("[BakeSims] Starting simulation bake...")
    bake_all_particle_systems()
    bake_all_cloth()
    bake_all_fluid()
    bake_all_rigid_bodies()
    print("[BakeSims] Done.")
