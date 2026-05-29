import subprocess
import os
from pathlib import Path
from blendpipe.export.formats import FORMAT_SPECS, get_format


def _get_ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, Exception):
        return "ffmpeg"


def frames_to_video(frames_dir: str, output_path: str,
                     fps: int = 30, fmt: str = "mp4",
                     frame_pattern: str = "frame_%04d.png") -> str:
    ffmpeg = _get_ffmpeg()
    spec = get_format(fmt)
    output_path = str(Path(output_path).with_suffix(spec.extension))
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    input_pattern = os.path.join(frames_dir, frame_pattern)

    if fmt == "gif":
        cmd = [
            ffmpeg, "-y",
            "-framerate", str(fps),
            "-i", input_pattern,
        ] + spec.ffmpeg_args + [output_path]
    else:
        cmd = [
            ffmpeg, "-y",
            "-framerate", str(fps),
            "-i", input_pattern,
        ] + spec.ffmpeg_args + [output_path]

    subprocess.run(cmd, check=True)
    return output_path


def add_audio_to_video(video_path: str, audio_path: str,
                        output_path: str,
                        normalize_loudness: bool = True,
                        video_fps: int = 30) -> str:
    ffmpeg = _get_ffmpeg()
    audio_filter = "loudnorm=I=-16:TP=-1.5:LRA=11" if normalize_loudness else "anull"

    cmd = [
        ffmpeg, "-y",
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "48000",
        "-af", audio_filter,
        "-shortest",
        output_path,
    ]
    subprocess.run(cmd, check=True)
    return output_path


def trim_video(input_path: str, output_path: str,
               start_seconds: float = 0.0, duration_seconds: float = None) -> str:
    ffmpeg = _get_ffmpeg()
    cmd = [ffmpeg, "-y", "-i", input_path]

    if start_seconds > 0:
        cmd += ["-ss", str(start_seconds)]
    if duration_seconds:
        cmd += ["-t", str(duration_seconds)]

    cmd += ["-c", "copy", output_path]
    subprocess.run(cmd, check=True)
    return output_path


def add_watermark(input_path: str, output_path: str,
                   watermark_path: str,
                   position: str = "bottom-right",
                   opacity: float = 0.7) -> str:
    ffmpeg = _get_ffmpeg()
    positions = {
        "bottom-right": "W-w-20:H-h-20",
        "bottom-left": "20:H-h-20",
        "top-right": "W-w-20:20",
        "top-left": "20:20",
        "center": "(W-w)/2:(H-h)/2",
    }
    pos = positions.get(position, positions["bottom-right"])

    cmd = [
        ffmpeg, "-y",
        "-i", input_path,
        "-i", watermark_path,
        "-filter_complex",
        f"[1:v]format=rgba,colorchannelmixer=aa={opacity}[logo];"
        f"[0:v][logo]overlay={pos}",
        "-c:v", "libx264",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        output_path,
    ]
    subprocess.run(cmd, check=True)
    return output_path


def scale_video(input_path: str, output_path: str,
                width: int = 1920, height: int = 1080) -> str:
    ffmpeg = _get_ffmpeg()
    cmd = [
        ffmpeg, "-y",
        "-i", input_path,
        "-vf", f"scale={width}:{height}:flags=lanczos",
        "-c:v", "libx264",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        output_path,
    ]
    subprocess.run(cmd, check=True)
    return output_path


def normalize_audio(input_path: str, output_path: str,
                     target_lufs: float = -16.0) -> str:
    ffmpeg = _get_ffmpeg()
    cmd = [
        ffmpeg, "-y",
        "-i", input_path,
        "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
        "-ar", "48000",
        output_path,
    ]
    subprocess.run(cmd, check=True)
    return output_path


def get_video_info(video_path: str) -> dict:
    cmd = [
        _get_ffmpeg().replace("ffmpeg", "ffprobe"),
        "-v", "quiet",
        "-print_format", "json",
        "-show_streams", "-show_format",
        video_path,
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        import json
        return json.loads(result.stdout)
    except Exception:
        return {}
