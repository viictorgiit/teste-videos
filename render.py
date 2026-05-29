#!/usr/bin/env python3
"""
BlendPipe — Professional Blender Video Production Pipeline

Usage examples:
  python render.py --template reels --style neon --duration 15 --text "PROMOÇÃO"
  python render.py --template youtube --style cinematic --duration 30 --engine cycles
  python render.py --template ads --style clean --duration 20 --audio track.mp3 --bpm 128
  python render.py --template reels --style holographic --duration 10 --render --format webm
  python render.py --list-styles
  python render.py --list-templates
"""

import argparse
import os
import sys
import subprocess
from pathlib import Path


TEMPLATES = {
    "reels": "blendpipe.templates.reels_template.ReelsTemplate",
    "ads": "blendpipe.templates.ads_template.AdsTemplate",
    "youtube": "blendpipe.templates.youtube_template.YouTubeTemplate",
}


def list_styles():
    from blendpipe.styles.style_registry import StyleRegistry, STYLES
    print("\nAvailable styles:")
    for name, cfg in STYLES.items():
        print(f"  {name:15s} — material: {cfg.primary_material}, "
              f"camera: {cfg.camera_animation}, text: {cfg.text_anim}")
    print()


def list_templates():
    from blendpipe.export.render_settings import PLATFORM_PRESETS
    print("\nAvailable templates:")
    for name, preset in PLATFORM_PRESETS.items():
        print(f"  {name:10s} — {preset['res_x']}×{preset['res_y']} "
              f"@ {preset['fps']}fps — {preset['description']}")
    print()


def build_scene(args) -> str:
    import importlib

    module_path, class_name = TEMPLATES[args.template].rsplit(".", 1)
    module = importlib.import_module(module_path)
    TemplateClass = getattr(module, class_name)

    template = TemplateClass(
        style=args.style,
        duration=args.duration,
        fps=args.fps,
        text=args.text,
        audio_path=args.audio,
        bpm=args.bpm,
        engine=args.engine,
        output_dir=args.output_dir,
        samples=args.samples,
    )
    return template.build()


def render_blend(blend_path: str, bake_sims: bool = False):
    blender_bin = _find_blender()
    if not blender_bin:
        print("[BlendPipe] ERROR: Blender not found. Install Blender and ensure it's in PATH.")
        print("  Download: https://www.blender.org/download/")
        sys.exit(1)

    if bake_sims:
        bake_script = os.path.abspath("scripts/bake_sims.py")
        print(f"[BlendPipe] Baking simulations...")
        subprocess.run(
            [blender_bin, "--background", blend_path, "--python", bake_script],
            check=True,
        )

    print(f"[BlendPipe] Rendering {blend_path}...")
    subprocess.run(
        [blender_bin, "--background", blend_path, "--render-anim"],
        check=True,
    )


def _find_blender() -> str | None:
    import shutil
    candidates = ["blender", "blender-4.3", "blender-4.2", "blender-4.1", "blender-4.0"]
    for candidate in candidates:
        path = shutil.which(candidate)
        if path:
            return path

    # Common install locations
    common_paths = [
        "/Applications/Blender.app/Contents/MacOS/Blender",
        "C:/Program Files/Blender Foundation/Blender 4.3/blender.exe",
        "C:/Program Files/Blender Foundation/Blender 4.2/blender.exe",
        "/usr/bin/blender",
        "/usr/local/bin/blender",
        os.path.expanduser("~/blender/blender"),
    ]
    for p in common_paths:
        if os.path.exists(p):
            return p

    blender_env = os.environ.get("BLENDER_BIN")
    if blender_env and os.path.exists(blender_env):
        return blender_env

    return None


def post_process(blend_path: str, args):
    from blendpipe.export.ffmpeg_delivery import frames_to_video, add_audio_to_video

    blend_stem = Path(blend_path).stem
    template_style = f"{args.template}_{args.style}"
    frames_dir = os.path.join(args.output_dir, "frames", template_style)

    if not os.path.exists(frames_dir):
        print(f"[BlendPipe] Frames dir not found: {frames_dir}")
        print("[BlendPipe] Run with --render first to generate frames.")
        return

    output_filename = f"{blend_stem}.{args.format.replace('mp4', 'mp4').replace('prores', 'mov')}"
    output_path = os.path.join(args.output_dir, "final", output_filename)
    os.makedirs(os.path.join(args.output_dir, "final"), exist_ok=True)

    print(f"[BlendPipe] Post-processing frames → {output_path}")
    video_path = frames_to_video(
        frames_dir=frames_dir,
        output_path=output_path,
        fps=args.fps,
        fmt=args.format,
    )

    if args.audio and os.path.exists(args.audio):
        final_with_audio = video_path.replace(
            Path(video_path).suffix,
            f"_audio{Path(video_path).suffix}"
        )
        add_audio_to_video(video_path, args.audio, final_with_audio,
                            normalize_loudness=True)
        print(f"[BlendPipe] Final with audio: {final_with_audio}")
    else:
        print(f"[BlendPipe] Final video: {video_path}")


def main():
    parser = argparse.ArgumentParser(
        description="BlendPipe — Professional Blender Video Production Pipeline",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    parser.add_argument("--template", "-t",
                         choices=list(TEMPLATES.keys()),
                         default="reels",
                         help="Scene template (default: reels)")
    parser.add_argument("--style", "-s",
                         choices=["neon", "cinematic", "holographic", "clean", "lo-fi"],
                         default="cinematic",
                         help="Visual style (default: cinematic)")
    parser.add_argument("--duration", "-d", type=int, default=15,
                         help="Duration in seconds (default: 15)")
    parser.add_argument("--fps", type=int, default=30,
                         help="Frames per second (default: 30)")
    parser.add_argument("--text", default="",
                         help="Main headline text")
    parser.add_argument("--audio", default="",
                         help="Path to audio file")
    parser.add_argument("--bpm", type=float, default=0.0,
                         help="BPM for beat sync (0 = disabled)")
    parser.add_argument("--engine",
                         choices=["eevee", "cycles"],
                         default=None,
                         help="Render engine override (default: per template)")
    parser.add_argument("--samples", type=int, default=None,
                         help="Render samples override")
    parser.add_argument("--format", "-f",
                         choices=["mp4", "mp4_4k", "prores", "prores4444", "webm", "gif"],
                         default="mp4",
                         help="Output format (default: mp4)")
    parser.add_argument("--render", "-r", action="store_true",
                         help="Render the .blend file after generation (requires Blender)")
    parser.add_argument("--bake-sims", action="store_true",
                         help="Bake physics sims before rendering")
    parser.add_argument("--post-process", "-p", action="store_true",
                         help="Post-process rendered frames to video")
    parser.add_argument("--output-dir", default="./output",
                         help="Output directory (default: ./output)")
    parser.add_argument("--blend-file", default=None,
                         help="Use existing .blend file (skip generation)")
    parser.add_argument("--list-styles", action="store_true",
                         help="List available styles and exit")
    parser.add_argument("--list-templates", action="store_true",
                         help="List available templates and exit")

    args = parser.parse_args()

    if args.list_styles:
        list_styles()
        return

    if args.list_templates:
        list_templates()
        return

    # ─── Step 1: Generate .blend ───────────────────────────────────────
    if args.blend_file:
        blend_path = args.blend_file
        print(f"[BlendPipe] Using existing .blend: {blend_path}")
    else:
        print(f"[BlendPipe] Generating scene...")
        print(f"  Template : {args.template}")
        print(f"  Style    : {args.style}")
        print(f"  Duration : {args.duration}s @ {args.fps}fps "
              f"({args.duration * args.fps} frames)")
        print(f"  Text     : {args.text or '(none)'}")
        print(f"  Audio    : {args.audio or '(none)'}")
        print(f"  BPM      : {args.bpm or '(none)'}")
        print(f"  Engine   : {args.engine or 'auto'}")
        print()
        blend_path = build_scene(args)

    # ─── Step 2: Render ────────────────────────────────────────────────
    if args.render:
        render_blend(blend_path, bake_sims=args.bake_sims)

    # ─── Step 3: Post-process ──────────────────────────────────────────
    if args.post_process or (args.render and args.format):
        post_process(blend_path, args)

    if not args.render and not args.post_process:
        print(f"\n[BlendPipe] .blend file ready: {blend_path}")
        print("\nNext steps:")
        print(f"  # Render locally:")
        print(f"  blender --background {blend_path} --render-anim")
        print(f"\n  # Or use the CLI:")
        blender_bin = _find_blender() or "blender"
        print(f"  python render.py --blend-file {blend_path} --render")


if __name__ == "__main__":
    main()
